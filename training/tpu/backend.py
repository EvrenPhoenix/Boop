"""TPU back-end for Boop training: PyTorch/XLA, one data-parallel replica per chip.

Target: Kaggle TPU v5e-8 (configs/tpu/v5e-8.json). Forward matmuls run under bfloat16 autocast over
float32 master weights (no loss scaling needed); gradients are averaged with xm.reduce_gradients; the
step's changing numbers travel as one device tensor so the update graph compiles once; attention uses
the Pallas flash kernel with segment ids once it has matched plain attention on the chip.

PyTorch/XLA rather than JAX: both back-ends then build the same PyTorch module (boop.model2), so a
checkpoint or weights file moves between GPU and TPU with no parameter mapping, and the data,
optimiser, loss and loop code is literally shared (training/common).

device_check proves the eight-chip set-up before a long run: TPU assignment and topology from every
worker, a SUM all-reduce, identical start, disjoint rank data, real non-zero gradients on every rank,
synchronised updates that keep replicas equal, the loss normalisation against a single-device
reference with unequal masks and an empty rank, bfloat16 autocast, flash against plain attention,
micro-batch calibration, CPU fallbacks and recompilation, and an exact save/reload/next-step
comparison plus rejection of a corrupted checkpoint. Calibration work is thrown away.
"""

import math
import os
import time
from pathlib import Path

import numpy as np

from training.common import checkpoint as ckpt
from training.common import data as D
from training.common import loop
from training.common.engine import Engine


class X:
    """Version-tolerant access to the installed torch_xla API: device, ranks, collectives, memory."""

    def __init__(self, plan):
        import torch_xla
        import torch_xla.core.xla_model as xm
        import torch_xla.runtime as xr
        self.torch_xla, self.xm, self.xr = torch_xla, xm, xr
        self.device = torch_xla.device() if hasattr(torch_xla, "device") else xm.xla_device()
        self.world = xr.world_size()
        self.rank = xr.global_ordinal()
        self.local = xr.local_ordinal() if hasattr(xr, "local_ordinal") else self.rank
        self.plan = plan
        self.engine_options = {"attn": "sdpa"}

    def versions(self):
        import torch
        v = {"torch": torch.__version__, "torch_xla": getattr(self.torch_xla, "__version__", "?"), "numpy": np.__version__}
        try:
            import importlib.metadata as md
            for pkg in ("libtpu", "libtpu-nightly", "jax", "jaxlib"):
                try:
                    v[pkg] = md.version(pkg)
                except md.PackageNotFoundError:
                    pass
        except Exception:  # noqa: BLE001
            pass
        return v

    def make_engine(self, plan):
        return XlaEngine(self, plan, **self.engine_options)

    def matmul_precision(self, level):
        set_matmul_precision(level)

    def close(self):
        pass

    def sync(self):
        if hasattr(self.torch_xla, "sync"):
            self.torch_xla.sync()
        else:
            self.xm.mark_step()

    def wait(self):
        self.sync()
        self.xm.wait_device_ops()

    def barrier(self, tag):
        self.xm.rendezvous(tag)

    def all_reduce_sum(self, t):
        return self.xm.all_reduce(self.xm.REDUCE_SUM, t)

    def all_reduce_max(self, t):
        return self.xm.all_reduce(self.xm.REDUCE_MAX, t)

    def all_gather(self, t):
        return self.xm.all_gather(t, dim=0)

    def print0(self, *a):
        if self.rank == 0:
            print(f"[{time.time() - loop.T_START:8.1f}s]", *a, flush=True)

    def memory(self):
        try:
            m = self.xm.get_memory_info(self.device)
        except Exception as e:  # noqa: BLE001
            return {"error": type(e).__name__}
        m = dict(m)
        if "bytes_used" in m:
            used, total = m["bytes_used"], m.get("bytes_limit")
        elif "kb_total" in m:
            total, used = m["kb_total"] * 1024, (m["kb_total"] - m["kb_free"]) * 1024
        else:
            used = total = None
        out = {"raw": m, "used_bytes": used, "total_bytes": total,
               "peak_bytes": m.get("peak_bytes_used", None)}
        if used is not None and total:
            out["used_percent"] = round(100 * used / total, 1)
        return out


def set_matmul_precision(level):
    try:
        import torch_xla
        if hasattr(torch_xla, "backends") and hasattr(torch_xla.backends, "set_mat_mul_precision"):
            torch_xla.backends.set_mat_mul_precision(level)
        else:
            torch_xla._XLAC._xla_set_mat_mul_precision(level)
    except Exception:  # noqa: BLE001
        pass


class XlaEngine(Engine):
    def __init__(self, x, plan, attn="sdpa"):
        super().__init__(x, plan)
        self.set_attention(attn)

    def set_attention(self, kind):
        from boop import model2
        self.attn = kind
        if kind == "flash":
            from torch_xla.experimental.custom_kernel import flash_attention

            def fa(q, k, v, seg):
                return flash_attention(q, k, v, causal=True, q_segment_ids=seg, kv_segment_ids=seg,
                                       sm_scale=1.0 / math.sqrt(q.shape[-1]))
            self.model.attn_fn = fa
        else:
            self.model.attn_fn = model2.sdpa_attention

    def autocast(self):
        return self.torch.autocast("xla", dtype=self.torch.bfloat16)

    def attention_mask(self, seg):
        # in flash mode the attention function receives the segment ids [B, T] themselves
        return seg if self.attn == "flash" else super().attention_mask(seg)

    def reduce_gradients(self):
        self.x.xm.reduce_gradients(self.opt)

    def report_extras(self):
        return {"fallback_ops": fallback_ops(), "compile_count": compile_count(), "attention": self.attn}


def fallback_ops():
    try:
        import torch_xla.debug.metrics as met
        if hasattr(met, "executed_fallback_ops"):
            return list(met.executed_fallback_ops())
        return [n for n in met.counter_names() if n.startswith("aten::")]
    except Exception as e:  # noqa: BLE001
        return [f"unknown ({type(e).__name__})"]


def compile_count():
    try:
        import torch_xla.debug.metrics as met
        d = met.metric_data("CompileTime")
        return int(d[0]) if d else 0
    except Exception:  # noqa: BLE001
        return -1



# --------------------------------------------------------------------------------------- checks
def calibrate(x, eng, arrays, order, plan, report):
    """Throughput of each micro-batch and accumulation split that makes up one update, smallest micro-batch first."""
    calib = []
    for (b, a) in plan["hardware"]["calibration"]["candidates"]:
        if b * a * x.world != plan["global_rows_per_update"]:
            continue
        try:
            res = loop.time_updates(x, eng, arrays, order, b, a, start=2, n_warm=2,
                                    n_time=plan["hardware"]["calibration"]["updates_per_candidate"] - 2)
            res.update({"batch_per_chip": b, "accum": a})
        except Exception as e:  # noqa: BLE001
            res = {"batch_per_chip": b, "accum": a, "error": f"{type(e).__name__}: {str(e)[:300]}"}
        calib.append(res)
        x.print0("calibration", res)
        if "error" in res or (res.get("memory_max_percent") or 0) > 45:
            break  # doubling the micro-batch roughly doubles activation memory
    report["calibration"] = calib
    return calib


def device_check(x, args, plan, report):
    """Eight-chip checks on the real TPU; every engine made here is discarded. Returns the calibration choice."""
    import torch
    torch.manual_seed(0)
    n_dev = plan["hardware"]["devices"]
    # 1. assignment and topology from every worker
    env = {k: os.environ.get(k) for k in ("PJRT_DEVICE", "TPU_ACCELERATOR_TYPE", "TPU_WORKER_ID", "TPU_SKIP_MDS_QUERY",
                                          "XLA_USE_BF16", "TPU_PROCESS_BOUNDS", "TPU_VISIBLE_CHIPS")}
    info = {"rank": x.rank, "local": x.local, "world": x.world, "device": str(x.device), "pid": os.getpid(), "env": env}
    try:
        info["hw"] = x.xm.xla_device_hw(x.device)
    except Exception as e:  # noqa: BLE001
        info["hw"] = f"unknown ({type(e).__name__})"
    for fn in ("device_type", "global_device_count", "local_device_count", "addressable_device_count",
               "global_runtime_device_count", "process_index", "process_count"):
        if hasattr(x.xr, fn):
            try:
                info[fn] = getattr(x.xr, fn)()
            except Exception as e:  # noqa: BLE001
                info[fn] = f"error {type(e).__name__}"
    try:
        info["device_attributes"] = x.xr.runtime_device_attributes(str(x.device))
    except Exception as e:  # noqa: BLE001
        info["device_attributes"] = f"unknown ({type(e).__name__})"
    if x.rank == 0:
        try:
            report["global_device_attributes"] = x.xr.global_runtime_device_attributes()
        except Exception as e:  # noqa: BLE001
            report["global_device_attributes"] = f"unknown ({type(e).__name__})"
    info["memory_start"] = x.memory()
    loop.write_rank("info", x.rank, info)
    infos = loop.collect(x, "info")
    ok = True
    if x.rank == 0:
        ranks = sorted(i["rank"] for i in infos)
        ok = ranks == list(range(n_dev)) and all(i["world"] == n_dev for i in infos) and \
            all(str(i["hw"]).upper() == "TPU" for i in infos) and len({i["device"] + str(i["pid"]) for i in infos}) == n_dev
        report["workers"] = infos
        report["assignment_ok"] = ok
        x.print0("workers", [(i["rank"], i["device"], i["hw"], (i.get("device_attributes") or {}) if isinstance(i.get("device_attributes"), dict) else i.get("device_attributes")) for i in infos])
    flag = x.all_reduce_sum(torch.tensor([0.0 if ok else 1.0], device=x.device)).item()
    if x.world != n_dev or flag:
        raise SystemExit(f"TPU assignment check failed (world {x.world})")

    # 2. SUM all-reduce of one per rank
    s = x.all_reduce_sum(torch.ones(1, device=x.device)).item()
    loop.write_rank("allreduce", x.rank, {"rank": x.rank, "sum": s})
    ar = loop.collect(x, "allreduce")
    if s != float(n_dev):
        raise SystemExit(f"all-reduce gave {s} on rank {x.rank}")
    if x.rank == 0:
        report["all_reduce_sum_of_ones"] = [a["sum"] for a in ar]

    # 3. identical start
    eng = XlaEngine(x, plan)
    report["parameters"] = eng.n_params
    cs = x.all_gather(eng.checksum()[None]).cpu()
    if not torch.equal(cs.min(0).values, cs.max(0).values):
        raise SystemExit("replicas differ at start")
    report["start_checksums_equal"] = True

    arrays = {n: D.Arrays(args.data, n) for n in plan["data"]["train_arrays"]}
    order = D.PhaseOrder(plan["phases"][0], arrays, plan["data_seed"], plan["global_rows_per_update"])

    # 4. disjoint rank data (every rank can derive every rank's rows)
    rows_all = []
    for r in range(x.world):
        _, meta = D.update_batches(arrays, order, 0, r, x.world, 2)
        rows_all.append(meta["rows"])
    flat = [z for rr in rows_all for z in rr]
    if len(flat) != len(set(flat)) or len(flat) != plan["global_rows_per_update"]:
        raise SystemExit("rank data overlap")
    report["rank_rows_disjoint"] = True

    # 5/6. real work on every rank, synchronised update keeps replicas equal
    mbs, meta = D.update_batches(arrays, order, 0, x.rank, x.world, 2)
    for b in mbs:
        eng.micro(eng.to_dev(b))
    local_norm = eng.grad_norm()
    norms = x.all_gather(local_norm[None]).cpu()
    before = eng.checksum()
    eng.update(1e-4)
    x.sync()
    after = x.all_gather(eng.checksum()[None]).cpu()
    loop.write_rank("work", x.rank, {"rank": x.rank, "local_grad_norm": float(norms[x.rank]), "valid_targets_local": int(sum(b["nvalid"] for b in mbs)),
                                "tokens_local": int(sum(b["ntok"] for b in mbs)), "first_rows": meta["rows"][:3]})
    work = loop.collect(x, "work")
    if not (torch.isfinite(norms).all() and (norms > 0).all()):
        raise SystemExit(f"bad local gradients {norms.tolist()}")
    if len(set(round(float(n), 6) for n in norms)) < n_dev:
        raise SystemExit("identical local gradients on different ranks: data is not rank-specific")
    if torch.equal(before.cpu(), after[x.rank]):
        raise SystemExit("update did not change the model")
    spread = (after.max(0).values - after.min(0).values).abs().max().item()
    if spread != 0.0:
        raise SystemExit(f"replicas diverged after a synchronised update (spread {spread})")
    if x.rank == 0:
        report["per_rank_work"] = work
        report["replicas_equal_after_update"] = {"tolerance": 0.0, "spread": spread}

    # 7. BF16 autocast and FP32 masters
    _, _, logits_dtype = eng.forward_loss(eng.to_dev(mbs[0]))
    report["autocast_logits_dtype"] = str(logits_dtype)
    report["master_weight_dtypes"] = sorted({str(p.dtype) for p in eng.model.parameters()})
    if "bfloat16" not in str(logits_dtype) or report["master_weight_dtypes"] != ["torch.float32"]:
        raise SystemExit("precision set-up is not BF16 autocast over FP32 masters")
    for p in eng.model.parameters():
        p.grad.zero_()

    # 8. loss normalisation vs a single-device reference, unequal masks and one empty rank (FP32).
    # The reference runs all the rows on one chip with plain attention, so the rows are cut short: at full length it
    # needs more than a v5e chip has free (TPU version 6, 24 December 2026).
    x.sync()  # separate programs, so that no earlier graph is carried into the reference
    set_matmul_precision('highest')
    rng = np.random.default_rng(5)
    n_ref = 2 * x.world
    refs = order.rows(1)[:n_ref]
    tok, seg, msk = (a[:, :257] for a in D.gather(arrays, refs))
    keep = rng.random(msk.shape) < np.linspace(0.2, 1.0, n_ref)[:, None]
    msk = (msk * keep).astype(np.uint8)
    empty = 3 if x.world > 3 else None
    if empty is not None:
        msk[2 * empty:2 * empty + 2] = 0  # that rank's two rows contribute nothing
    G = int(D.valid_targets(seg, msk).sum())
    mine = D.make_batch(tok[2 * x.rank:2 * x.rank + 2], seg[2 * x.rank:2 * x.rank + 2], msk[2 * x.rank:2 * x.rank + 2], x.world / G)
    eng.micro(eng.to_dev(mine), autocast=False)
    eng.reduce_gradients()
    dist = [p.grad.detach().clone() for p in eng.model.parameters()]
    for p in eng.model.parameters():
        p.grad.zero_()
    x.sync()
    full = D.make_batch(tok, seg, msk, 1.0 / G)
    eng.micro(eng.to_dev(full), autocast=False)
    ref = [p.grad.detach().clone() for p in eng.model.parameters()]
    x.sync()
    num = sum(((a - b) ** 2).sum() for a, b in zip(dist, ref))
    den = sum((b ** 2).sum() for b in ref)
    rel = torch.sqrt(num / den).item()
    for p in eng.model.parameters():
        p.grad.zero_()
    report.setdefault("loss_normalisation", {})[f"rank{x.rank}"] = rel
    rels = x.all_gather(torch.tensor([rel], device=x.device)).cpu().tolist()
    set_matmul_precision('default')
    report["loss_normalisation"] = {"relative_l2_difference_by_rank": rels, "tolerance": 1e-3, "global_valid_targets": G,
                                    "empty_rank": empty, "reduction": "xm.reduce_gradients averages (scale 1/world)"}
    if max(rels) > 1e-3:
        raise SystemExit(f"distributed gradient differs from the reference: {rels}")
    del dist, ref

    # 9. flash attention vs plain attention (values and gradients), on this chip
    try:
        from torch_xla.experimental.custom_kernel import flash_attention  # noqa: F401
        B, H, T, HD = 2, 12, 1024, 64
        g = torch.Generator().manual_seed(3)
        inputs = [torch.randn(B, H, T, HD, generator=g) for _ in range(3)]
        segn = np.repeat(np.array([[1] * 300 + [2] * 500 + [3] * 224], dtype=np.int32), B, 0)
        segt = torch.from_numpy(segn).to(x.device)
        from boop.model2 import segment_mask, sdpa_attention
        eng.set_attention("flash")
        res, flash_ok = {}, True
        # fp32 checks the arithmetic closely; bf16 is what the model hands to attention under autocast
        for name, dtype, tol in (("fp32", torch.float32, 2e-3), ("bf16", torch.bfloat16, 5e-2)):
            q, k, v = (t.to(dtype).to(x.device).requires_grad_(True) for t in inputs)
            o1 = eng.model.attn_fn(q, k, v, segt)
            g1 = torch.autograd.grad((o1.float() ** 2).sum(), (q, k, v))
            o2 = sdpa_attention(q, k, v, segment_mask(segt))
            g2 = torch.autograd.grad((o2.float() ** 2).sum(), (q, k, v))
            d_out = (o1.float() - o2.float()).abs().max().item()
            d_grad = max((a.float() - b.float()).abs().max().item() / (b.float().abs().max().item() + 1e-9)
                         for a, b in zip(g1, g2))
            res[name] = {"max_abs_out_diff": d_out, "max_rel_grad_diff": d_grad, "tolerance": tol}
            flash_ok = flash_ok and d_out < tol and d_grad < tol
        report["flash_attention"] = {**res, "ok": flash_ok}
    except Exception as e:  # noqa: BLE001
        report["flash_attention"] = {"ok": False, "error": f"{type(e).__name__}: {str(e)[:300]}"}
    okf = x.all_reduce_sum(torch.tensor([1.0 if report["flash_attention"]["ok"] else 0.0], device=x.device)).item() == x.world
    eng.set_attention("flash" if okf else "sdpa")
    report["attention_used"] = eng.attn
    x.print0("flash", report["flash_attention"], "using", eng.attn)

    # 10. calibration (complete updates; pilot work is discarded afterwards)
    calib = calibrate(x, eng, arrays, order, plan, report)
    good = [c for c in calib if "error" not in c and (c.get("memory_max_percent") or 0) < 90]
    if not good and eng.attn == "flash":
        # flash passed on its own but not inside training: fall back to plain attention rather than stop
        report["flash_calibration_failed"] = calib
        x.print0("no calibration candidate with flash attention: trying plain attention")
        eng = XlaEngine(x, plan, attn="sdpa")  # fresh tensors after the failed programs
        report["attention_used"] = eng.attn
        calib = calibrate(x, eng, arrays, order, plan, report)
        good = [c for c in calib if "error" not in c and (c.get("memory_max_percent") or 0) < 90]
    best = max(good, key=lambda c: c["tokens_per_s"]) if good else None
    report["calibration_choice"] = best and {"batch_per_chip": best["batch_per_chip"], "accum": best["accum"]}
    report["fallback_ops"] = fallback_ops()
    report["compile_count"] = compile_count()

    # 11. save / reload / next update, and a corrupted checkpoint is rejected
    eng2 = XlaEngine(x, plan, attn=eng.attn)
    del eng
    bb, aa = (best["batch_per_chip"], best["accum"]) if best else (4, 4)
    for u in range(3):
        loop.run_update(x, eng2, arrays, order, u, aa)
    fp = {"recipe_sha256": "check", "tokenizer_sha256": "check", "data_sha256": "check", "model": "check"}
    d = Path("/tmp/boop-check-ckpt")
    if x.rank == 0:
        st = eng2.state({"phase_index": 0, "update": 3}, fp, {})
        meta = ckpt.save(st, d, 0, 3, fp, keep=2)
        report["checkpoint_meta"] = {k: meta[k] for k in ("bytes", "seconds", "sha256")}
    x.barrier("saved")
    loss_a, ck_a, lr_a = loop.run_update(x, eng2, arrays, order, 3, aa, want_checksum=True)
    st, meta = ckpt.load_best_available([d], fp, log=x.print0)
    eng2.load(st)
    eng2.opt.steps = st["optimizer"]["steps"]
    loss_b, ck_b, lr_b = loop.run_update(x, eng2, arrays, order, 3, aa, want_checksum=True)
    rows_a = order.rows(4)[:3]
    report["resume_test"] = {"loss_continuous": loss_a, "loss_resumed": loss_b, "lr": [lr_a, lr_b],
                             "checksum_continuous": ck_a, "checksum_resumed": ck_b, "next_rows_from_cursor": [f"{n}:{i}" for n, i in rows_a],
                             "tolerance": "exact (same compiled graphs, same data, deterministic reductions)",
                             "equal": loss_a == loss_b and ck_a == ck_b and lr_a == lr_b}
    x.print0("resume", report["resume_test"])
    if x.rank == 0:
        # corrupt the newest checkpoint copy and check that the older valid one is chosen
        st2 = eng2.state({"phase_index": 0, "update": 4}, fp, {})
        ckpt.save(st2, d, 0, 4, fp, keep=3)
        bad = d / "ckpt-p0-u000004.pt"
        with open(bad, "r+b") as f:
            f.seek(1000)
            byte = f.read(1)
            f.seek(1000)
            f.write(bytes([byte[0] ^ 0xFF]))
        _, m2 = ckpt.load_best_available([d], fp, log=print)
        report["corrupt_checkpoint_rejected"] = m2 is not None and m2["progress"]["update"] == 3
        import shutil
        shutil.rmtree(d)
    x.barrier("check-done")
    report["memory_end"] = x.memory()
    return best


