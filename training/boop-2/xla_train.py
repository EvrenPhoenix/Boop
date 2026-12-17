"""Boop 2 trainer for Kaggle TPU v5e-8 (PyTorch/XLA, one data-parallel replica per chip).

    python training/boop-2/xla_train.py --stage check --data DATA --out /kaggle/working
    python training/boop-2/xla_train.py --stage train --data DATA --out /kaggle/working [--batch B --accum A]

check  proves the eight-chip set-up before any long run: TPU assignment and topology from every
       worker, a SUM all-reduce, identical start, disjoint rank data, real non-zero gradients on every
       rank, synchronised updates that keep replicas equal, the loss normalisation against a
       single-device reference with unequal masks and an empty rank, BF16 autocast, CPU fallbacks and
       recompilation, flash attention against plain attention, micro-batch calibration, HBM per rank,
       and an exact save/reload/next-step comparison plus rejection of a corrupted checkpoint.
       Calibration work is thrown away.
train  runs the plan's phases from scratch or from the most advanced trusted checkpoint, with a
       deadline watchdog, periodic verified checkpoints and a final clean save.

Every rank runs the same code; only global rank 0 writes files in the output folder. Any failed check
raises on every rank, which stops the whole worker group.
"""

import argparse
import hashlib
import json
import math
import os
import sys
import time
import traceback
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

T_START = time.time()


# ----------------------------------------------------------------------------------- XLA wrappers
class X:
    """Version-tolerant access to the installed torch_xla API."""

    def __init__(self):
        import torch_xla
        import torch_xla.core.xla_model as xm
        import torch_xla.runtime as xr
        self.torch_xla, self.xm, self.xr = torch_xla, xm, xr
        self.device = torch_xla.device() if hasattr(torch_xla, "device") else xm.xla_device()
        self.world = xr.world_size()
        self.rank = xr.global_ordinal()
        self.local = xr.local_ordinal() if hasattr(xr, "local_ordinal") else self.rank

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
            print(f"[{time.time() - T_START:8.1f}s]", *a, flush=True)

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


def fingerprint_files(paths):
    h = hashlib.sha256()
    for p in paths:
        h.update(Path(p).read_bytes())
    return h.hexdigest()


# ------------------------------------------------------------------------------------- optimiser
class AdamW:
    """Decoupled AdamW whose step-dependent numbers arrive as one device tensor, so the compiled
    update graph is the same every step (no recompilation from changing Python floats)."""

    def __init__(self, model, betas, eps, weight_decay):
        import torch
        self.b1, self.b2 = betas
        self.eps, self.wd = eps, weight_decay
        self.names, self.params, self.decay = [], [], []
        for n, p in model.named_parameters():
            self.names.append(n)
            self.params.append(p)
            self.decay.append(p.dim() == 2 and not n.startswith("embed"))
        self.m = [torch.zeros_like(p) for p in self.params]
        self.v = [torch.zeros_like(p) for p in self.params]
        self.param_groups = [{"params": self.params}]  # for xm.reduce_gradients
        self.steps = 0

    def step(self, hp):
        """hp = tensor([lr, 1 - b1^t, 1 - b2^t]) on the device."""
        import torch
        lr, bc1, bc2 = hp[0], hp[1], hp[2]
        with torch.no_grad():
            for p, m, v, d in zip(self.params, self.m, self.v, self.decay):
                g = p.grad
                m.mul_(self.b1).add_(g, alpha=1 - self.b1)
                v.mul_(self.b2).addcmul_(g, g, value=1 - self.b2)
                if d:
                    p.mul_(1 - lr * self.wd)
                p.sub_((lr / bc1) * m / ((v / bc2).sqrt() + self.eps))
        self.steps += 1

    def hyper(self, lr):
        t = self.steps + 1
        return [lr, 1 - self.b1 ** t, 1 - self.b2 ** t]

    def state_dict(self):
        return {"steps": self.steps, "m": {n: m.cpu() for n, m in zip(self.names, self.m)},
                "v": {n: v.cpu() for n, v in zip(self.names, self.v)}}

    def load_state_dict(self, s, device):
        self.steps = s["steps"]
        for i, n in enumerate(self.names):
            self.m[i].copy_(s["m"][n].to(device))
            self.v[i].copy_(s["v"][n].to(device))


def lr_at(phase, u, updates):
    peak, wu, fin = phase["peak_lr"], phase["warmup_updates"], phase["final_lr_fraction"]
    if u < wu:
        return peak * (u + 1) / wu
    t = (u - wu) / max(1, updates - wu)
    return peak * (fin + (1 - fin) * 0.5 * (1 + math.cos(math.pi * min(1.0, t))))


# ---------------------------------------------------------------------------------- train steps
class Engine:
    def __init__(self, x, plan, attn="sdpa"):
        import torch
        from boop import model2
        self.torch, self.x, self.plan = torch, x, plan
        torch.manual_seed(plan["model"]["init_seed"])
        cfg = model2.Config(**{k: plan["model"][k] for k in ("vocab", "width", "layers", "heads", "head_dim", "ffn", "context",
                                                              "rope_theta", "norm_eps")})
        self.model = model2.Boop2(cfg)
        self.model.reset_parameters(seed=plan["model"]["init_seed"])
        self.n_params = model2.assert_design(self.model)
        self.model.to(x.device)
        self.set_attention(attn)
        o = plan["optimizer"]
        self.opt = AdamW(self.model, tuple(o["betas"]), o["eps"], o["weight_decay"])
        for p in self.model.parameters():
            p.grad = torch.zeros_like(p)
        self.clip = o["clip_global_norm"]

    def set_attention(self, kind):
        from boop import model2
        self.attn = kind
        if kind == "flash":
            from torch_xla.experimental.custom_kernel import flash_attention

            def fa(q, k, v, mask):
                seg = mask  # in flash mode the 'mask' argument carries segment ids [B, T]
                return flash_attention(q, k, v, causal=True, q_segment_ids=seg, kv_segment_ids=seg,
                                       sm_scale=1.0 / math.sqrt(q.shape[-1]))
            self.model.attn_fn = fa
        else:
            self.model.attn_fn = model2.sdpa_attention

    def to_dev(self, b):
        t = self.torch
        d = self.x.device
        return {k: t.from_numpy(np.ascontiguousarray(v)).to(d) for k, v in b.items() if isinstance(v, np.ndarray)}

    def forward_loss(self, b, autocast=True):
        t = self.torch
        F = t.nn.functional
        from boop.model2 import segment_mask
        mask = b["seg"] if self.attn == "flash" else segment_mask(b["seg"])
        ctx = t.autocast("xla", dtype=t.bfloat16) if autocast else _null()
        with ctx:
            h, _ = self.model.hidden(b["ids"].long(), b["pos"], b["seg"], mask=mask)
            logits = self.model.logits(h)
        ce = F.cross_entropy(logits.float().reshape(-1, logits.shape[-1]), b["tgt"].reshape(-1), reduction="none")
        w = b["w"].reshape(-1)
        return (ce * w).sum(), (ce * (w > 0)).sum(), logits.dtype

    def micro(self, b, autocast=True):
        loss, raw, _ = self.forward_loss(b, autocast)
        loss.backward()  # outside autocast
        return loss.detach(), raw.detach()

    def grad_norm(self):
        t = self.torch
        return t.sqrt(sum((p.grad.float() ** 2).sum() for p in self.model.parameters()))

    def update(self, lr):
        """One averaging all-reduce, clip, plain step, zero gradients. Returns the global norm (device)."""
        t = self.torch
        self.x.xm.reduce_gradients(self.opt)
        norm = self.grad_norm()
        coef = t.clamp(self.clip / (norm + 1e-6), max=1.0)
        for p in self.model.parameters():
            p.grad.mul_(coef)
        hp = t.tensor(self.opt.hyper(lr), dtype=t.float32).to(self.x.device)
        self.opt.step(hp)
        for p in self.model.parameters():
            p.grad.zero_()
        return norm

    def checksum(self):
        t = self.torch
        with t.no_grad():
            s = sum(p.float().sum() for p in self.model.parameters())
            a = sum(p.float().abs().sum() for p in self.model.parameters())
        return t.stack([s, a])

    def state(self, progress, fingerprints, rng_by_rank):
        return {"model": {k: v.cpu() for k, v in self.model.state_dict().items()},
                "optimizer": self.opt.state_dict(), "progress": progress, "fingerprints": fingerprints,
                "rng": rng_by_rank, "plan": self.plan}

    def load(self, st):
        t = self.torch
        self.model.load_state_dict({k: v.to(self.x.device) for k, v in st["model"].items()})
        self.opt.load_state_dict(st["optimizer"], self.x.device)
        for p in self.model.parameters():
            p.grad = t.zeros_like(p)


class _null:
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


# ----------------------------------------------------------------------------------- reporting
def rank_file(tag, rank):
    return Path("/tmp/boop2-ranks") / f"{tag}-r{rank}.json"


def write_rank(tag, rank, obj):
    p = rank_file(tag, rank)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, default=str))


def collect(x, tag):
    x.barrier("collect-" + tag)
    if x.rank != 0:
        return None
    return [json.loads(rank_file(tag, r).read_text()) for r in range(x.world)]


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


def rng_states():
    import random
    import torch
    return {"torch": torch.get_rng_state().numpy().tobytes().hex(), "numpy": str(np.random.get_state()[1][:4].tolist()),
            "python": hash(random.getstate()) & 0xFFFFFFFF}


# --------------------------------------------------------------------------------------- checks
def stage_check(x, args, plan, report):
    import torch
    import data2
    torch.manual_seed(0)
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
    write_rank("info", x.rank, info)
    infos = collect(x, "info")
    ok = True
    if x.rank == 0:
        ranks = sorted(i["rank"] for i in infos)
        ok = ranks == list(range(8)) and all(i["world"] == 8 for i in infos) and \
            all(str(i["hw"]).upper() == "TPU" for i in infos) and len({i["device"] + str(i["pid"]) for i in infos}) == 8
        report["workers"] = infos
        report["assignment_ok"] = ok
        x.print0("workers", [(i["rank"], i["device"], i["hw"], (i.get("device_attributes") or {}) if isinstance(i.get("device_attributes"), dict) else i.get("device_attributes")) for i in infos])
    flag = x.all_reduce_sum(torch.tensor([0.0 if ok else 1.0], device=x.device)).item()
    if x.world != 8 or flag:
        raise SystemExit(f"TPU assignment check failed (world {x.world})")

    # 2. SUM all-reduce of one per rank
    s = x.all_reduce_sum(torch.ones(1, device=x.device)).item()
    write_rank("allreduce", x.rank, {"rank": x.rank, "sum": s})
    ar = collect(x, "allreduce")
    if s != 8.0:
        raise SystemExit(f"all-reduce gave {s} on rank {x.rank}")
    if x.rank == 0:
        report["all_reduce_sum_of_ones"] = [a["sum"] for a in ar]

    # 3. identical start
    eng = Engine(x, plan, attn="sdpa")
    report["parameters"] = eng.n_params
    cs = x.all_gather(eng.checksum()[None]).cpu()
    if not torch.equal(cs.min(0).values, cs.max(0).values):
        raise SystemExit("replicas differ at start")
    report["start_checksums_equal"] = True

    arrays = {"pretrain.train": data2.Arrays(args.data, "pretrain.train"), "sft.train": data2.Arrays(args.data, "sft.train")}
    order = data2.PhaseOrder(plan["phases"][0], arrays, plan["data_seed"], plan["global_rows_per_update"])

    # 4. disjoint rank data (every rank can derive every rank's rows)
    rows_all = []
    for r in range(x.world):
        _, meta = data2.update_batches(arrays, order, 0, r, x.world, 2)
        rows_all.append(meta["rows"])
    flat = [z for rr in rows_all for z in rr]
    if len(flat) != len(set(flat)) or len(flat) != plan["global_rows_per_update"]:
        raise SystemExit("rank data overlap")
    report["rank_rows_disjoint"] = True

    # 5/6. real work on every rank, synchronised update keeps replicas equal
    mbs, meta = data2.update_batches(arrays, order, 0, x.rank, x.world, 2)
    for b in mbs:
        eng.micro(eng.to_dev(b))
    local_norm = eng.grad_norm()
    norms = x.all_gather(local_norm[None]).cpu()
    before = eng.checksum()
    eng.update(1e-4)
    x.sync()
    after = x.all_gather(eng.checksum()[None]).cpu()
    write_rank("work", x.rank, {"rank": x.rank, "local_grad_norm": float(norms[x.rank]), "valid_targets_local": int(sum(b["nvalid"] for b in mbs)),
                                "tokens_local": int(sum(b["ntok"] for b in mbs)), "first_rows": meta["rows"][:3]})
    work = collect(x, "work")
    if not (torch.isfinite(norms).all() and (norms > 0).all()):
        raise SystemExit(f"bad local gradients {norms.tolist()}")
    if len(set(round(float(n), 6) for n in norms)) < 8:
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

    # 8. loss normalisation vs a single-device reference, unequal masks and one empty rank (FP32)
    set_matmul_precision('highest')
    rng = np.random.default_rng(5)
    refs = order.rows(1)[:16]
    tok, seg, msk = data2.gather(arrays, refs)
    keep = rng.random(msk.shape) < np.linspace(0.2, 1.0, 16)[:, None]
    msk = (msk * keep).astype(np.uint8)
    msk[6:8] = 0  # rank 3's two rows contribute nothing
    G = int(data2.valid_targets(seg, msk).sum())
    mine = data2.make_batch(tok[2 * x.rank:2 * x.rank + 2], seg[2 * x.rank:2 * x.rank + 2], msk[2 * x.rank:2 * x.rank + 2], x.world / G)
    eng.micro(eng.to_dev(mine), autocast=False)
    x.xm.reduce_gradients(eng.opt)
    dist = [p.grad.detach().clone() for p in eng.model.parameters()]
    for p in eng.model.parameters():
        p.grad.zero_()
    full = data2.make_batch(tok, seg, msk, 1.0 / G)
    eng.micro(eng.to_dev(full), autocast=False)
    ref = [p.grad.detach().clone() for p in eng.model.parameters()]
    num = sum(((a - b) ** 2).sum() for a, b in zip(dist, ref))
    den = sum((b ** 2).sum() for b in ref)
    rel = torch.sqrt(num / den).item()
    for p in eng.model.parameters():
        p.grad.zero_()
    report.setdefault("loss_normalisation", {})[f"rank{x.rank}"] = rel
    rels = x.all_gather(torch.tensor([rel], device=x.device)).cpu().tolist()
    set_matmul_precision('default')
    report["loss_normalisation"] = {"relative_l2_difference_by_rank": rels, "tolerance": 1e-3, "global_valid_targets": G,
                                    "empty_rank": 3, "reduction": "xm.reduce_gradients averages (scale 1/world)"}
    if max(rels) > 1e-3:
        raise SystemExit(f"distributed gradient differs from the reference: {rels}")
    del dist, ref

    # 9. flash attention vs plain attention (values and gradients), on this chip
    try:
        from torch_xla.experimental.custom_kernel import flash_attention  # noqa: F401
        B, H, T, D = 2, 12, 1024, 64
        g = torch.Generator().manual_seed(3)
        q, k, v = (torch.randn(B, H, T, D, generator=g).to(x.device).requires_grad_(True) for _ in range(3))
        segn = np.repeat(np.array([[1] * 300 + [2] * 500 + [3] * 224], dtype=np.int32), B, 0)
        segt = torch.from_numpy(segn).to(x.device)
        from boop.model2 import segment_mask, sdpa_attention
        eng.set_attention("flash")
        o1 = eng.model.attn_fn(q, k, v, segt)
        l1 = (o1.float() ** 2).sum()
        g1 = torch.autograd.grad(l1, (q, k, v))
        o2 = sdpa_attention(q, k, v, segment_mask(segt))
        l2 = (o2.float() ** 2).sum()
        g2 = torch.autograd.grad(l2, (q, k, v))
        d_out = (o1 - o2).abs().max().item()
        d_grad = max((a - b).abs().max().item() / (b.abs().max().item() + 1e-9) for a, b in zip(g1, g2))
        flash_ok = d_out < 2e-3 and d_grad < 2e-3
        report["flash_attention"] = {"max_abs_out_diff": d_out, "max_rel_grad_diff": d_grad, "ok": flash_ok}
    except Exception as e:  # noqa: BLE001
        report["flash_attention"] = {"ok": False, "error": f"{type(e).__name__}: {str(e)[:300]}"}
    okf = x.all_reduce_sum(torch.tensor([1.0 if report["flash_attention"]["ok"] else 0.0], device=x.device)).item() == x.world
    eng.set_attention("flash" if okf else "sdpa")
    report["attention_used"] = eng.attn
    x.print0("flash", report["flash_attention"], "using", eng.attn)

    # 10. calibration (complete updates; pilot work is discarded afterwards)
    calib = []
    for (b, a) in plan["calibration"]["candidates"]:
        if b * a * x.world != plan["global_rows_per_update"]:
            continue
        try:
            res = time_updates(x, eng, arrays, order, b, a, start=2, n_warm=2, n_time=plan["calibration"]["updates_per_candidate"] - 2)
            res.update({"batch_per_chip": b, "accum": a})
        except Exception as e:  # noqa: BLE001
            res = {"batch_per_chip": b, "accum": a, "error": f"{type(e).__name__}: {str(e)[:300]}"}
        calib.append(res)
        x.print0("calibration", res)
        if "error" in res or (res.get("hbm_max_percent") or 0) > 45:
            break  # doubling the micro-batch roughly doubles activation memory
    report["calibration"] = calib
    good = [c for c in calib if "error" not in c and (c.get("hbm_max_percent") or 0) < 90]
    best = max(good, key=lambda c: c["tokens_per_s"]) if good else None
    report["calibration_choice"] = best and {"batch_per_chip": best["batch_per_chip"], "accum": best["accum"]}
    report["fallback_ops"] = fallback_ops()
    report["compile_count"] = compile_count()

    # 11. save / reload / next update, and a corrupted checkpoint is rejected
    import ckpt
    eng2 = Engine(x, plan, attn=eng.attn)
    del eng
    bb, aa = (best["batch_per_chip"], best["accum"]) if best else (4, 4)
    for u in range(3):
        run_update(x, eng2, arrays, order, u, aa, plan)
    fp = {"plan_sha256": "check", "tokenizer_sha256": "check", "data_sha256": "check", "model": "boop-2"}
    d = Path(args.out) / "check-ckpt"
    if x.rank == 0:
        st = eng2.state({"phase_index": 0, "update": 3}, fp, {})
        meta = ckpt.save(st, d, 0, 3, fp, keep=2)
        report["checkpoint_meta"] = {k: meta[k] for k in ("bytes", "seconds", "sha256")}
    x.barrier("saved")
    loss_a, ck_a, lr_a = run_update(x, eng2, arrays, order, 3, aa, plan, want_checksum=True)
    st, meta = ckpt.load_best_available([d], fp, log=x.print0)
    eng2.load(st)
    eng2.opt.steps = st["optimizer"]["steps"]
    loss_b, ck_b, lr_b = run_update(x, eng2, arrays, order, 3, aa, plan, want_checksum=True)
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
    return report


def run_update(x, eng, arrays, order, u, accum, plan, want_checksum=False):
    import data2
    mbs, meta = data2.update_batches(arrays, order, u, x.rank, x.world, accum)
    lsum = None
    for b in mbs:
        loss, _ = eng.micro(eng.to_dev(b))
        lsum = loss if lsum is None else lsum + loss
    lr = lr_at(order.phase, u, order.updates)
    eng.update(lr)
    tot = x.all_reduce_sum(lsum) / x.world
    x.sync()
    out = [float(tot.item()), None, lr]
    if want_checksum:
        out[1] = eng.checksum().cpu().tolist()
    return tuple(out)


def time_updates(x, eng, arrays, order, b, a, start, n_warm, n_time):
    import torch
    import data2
    t_c0 = time.time()
    for u in range(start, start + n_warm):
        run_update(x, eng, arrays, order, u, a, eng.plan)
    x.wait()
    x.barrier(f"t0-{b}-{a}")
    t0 = time.time()
    toks = 0
    for u in range(start + n_warm, start + n_warm + n_time):
        mbs, _ = data2.update_batches(arrays, order, u, x.rank, x.world, a)
        toks += sum(m["ntok"] for m in mbs)
        for m in mbs:
            eng.micro(eng.to_dev(m))
        eng.update(lr_at(order.phase, u, order.updates))
        x.sync()
    x.wait()
    el = time.time() - t0
    slow = x.all_reduce_max(torch.tensor([el], device=x.device)).item()
    total = x.all_reduce_sum(torch.tensor([float(toks)], device=x.device)).item()
    mem = x.memory()
    peak = mem.get("peak_bytes")
    local_pct = 100.0 * peak / mem["total_bytes"] if peak and mem.get("total_bytes") else float(mem.get("used_percent") or 0)
    pct = x.all_reduce_max(torch.tensor([local_pct], device=x.device)).item()
    return {"updates_timed": n_time, "warmup_and_compile_s": round(t0 - t_c0, 1), "slowest_rank_s": round(slow, 3),
            "tokens_per_s": round(total / slow), "step_s": round(slow / n_time, 4), "hbm_max_percent": round(pct, 1),
            "hbm_measure": "reported peak" if peak else "sampled current use after the timed updates"}


# ---------------------------------------------------------------------------------------- train
def stage_train(x, args, plan, report):
    import torch
    import ckpt
    import data2
    out = Path(args.out)
    man = data2.load_manifest(args.data)
    fp = {"plan_sha256": fingerprint_files([HERE / "plan.json"]), "tokenizer_sha256": man["tokenizer"]["sha256"],
          "data_sha256": fingerprint_files([Path(args.data) / "SHA256SUMS.txt"]), "model": "boop-2",
          "code_sha256": os.environ.get("BOOP2_CODE_SHA256")}
    arrays = {n: data2.Arrays(args.data, n) for n in ("pretrain.train", "sft.train")}
    phases = plan["phases"]
    eng = Engine(x, plan, attn=args.attn)
    report.update(fingerprints=fp, attention=eng.attn, batch_per_chip=args.batch, accum=args.accum, parameters=eng.n_params)
    deadline = T_START + min(plan["session"]["cap_hours"] * 3600, args.max_hours * 3600) - plan["session"]["safety_margin_minutes"] * 60
    # resume
    pi, u0 = 0, 0
    counters = {"input_positions": 0, "nonpad_tokens": 0, "supervised_targets": 0, "by_phase": {}}
    st, meta = ckpt.load_best_available([out / "checkpoints", Path("/kaggle/input")], fp, log=x.print0)
    if st is not None:
        eng.load(st)
        pi, u0 = st["progress"]["phase_index"], st["progress"]["update"]
        counters = st["progress"]["counters"]
        report["resumed_from"] = {"file": meta["file"], "sha256": meta["sha256"], "progress": {"phase_index": pi, "update": u0}}
    else:
        report["resumed_from"] = None
    x.print0("start", {"phase": pi, "update": u0, "deadline_in_s": round(deadline - time.time())})
    mem_samples = {"startup": x.memory()}
    timing = {"_setup_s": round(time.time() - T_START, 1)}
    last_ck = time.time()
    log = []

    def save(kind="latest"):
        x.wait()
        rng = rng_states()
        write_rank("rng", x.rank, rng)
        allr = collect(x, "rng")
        if x.rank == 0:
            prog = {"phase_index": pi, "update": u, "phase": phases[pi]["name"], "counters": counters}
            m = ckpt.save(eng.state(prog, fp, allr), out / "checkpoints", pi, u, fp, keep=plan["checkpoint"]["keep_verified"], kind=kind)
            x.print0("checkpoint", m["file"], m["bytes"], m["seconds"], "s")
        x.barrier("ckpt-" + kind)

    u = u0
    stop = False
    while pi < len(phases) and not stop:
        ph = phases[pi]
        order = data2.PhaseOrder(ph, arrays, plan["data_seed"] + 1000 * pi, plan["global_rows_per_update"])
        report.setdefault("phases", {})[ph["name"]] = data2.describe(arrays, order)
        pc = counters["by_phase"].setdefault(ph["name"], {"updates": 0, "nonpad_tokens": 0, "supervised_targets": 0, "input_positions": 0})
        acc_loss = torch.zeros((), device=x.device)
        acc_n = 0
        bad = torch.zeros((), device=x.device)
        t_phase = time.time()
        while u < order.updates:
            tu = time.time()
            mbs, meta = data2.update_batches(arrays, order, u, x.rank, x.world, args.accum)
            t_in = time.time() - tu
            for b in mbs:
                loss, _ = eng.micro(eng.to_dev(b))
                acc_loss = acc_loss + loss
            lr = lr_at(ph, u, order.updates)
            norm = eng.update(lr)
            bad = bad + (~torch.isfinite(norm)).float()
            x.sync()
            acc_n += 1
            n_tok = meta["global_tokens"]
            for c in (counters, pc):
                c["nonpad_tokens"] += n_tok
                c["supervised_targets"] += meta["global_valid"]
                c["input_positions"] += plan["global_positions_per_update"]
            pc["updates"] += 1
            u += 1
            n_done = u - u0
            if n_done in (1, 11, 61):
                # drained, synchronised timing boundaries: update 1 includes compilation, 2-11 are the
                # first ten production updates after it, 12-61 are fifty steady-state updates
                x.wait()
                x.barrier(f"timing-{n_done}")
                now = time.time()
                if n_done == 1:
                    timing["first_update_with_compile_s"] = round(now - T_START - (timing.get("_setup_s") or 0), 1)
                    mem_samples["after_first_update"] = x.memory()
                else:
                    span = "first10" if n_done == 11 else "steady50"
                    el = x.all_reduce_max(torch.tensor([now - timing["_t"]], device=x.device)).item()
                    n_up = 10 if n_done == 11 else 50
                    timing[span] = {"updates": n_up, "slowest_rank_s": round(el, 2), "nonpad_tokens": timing["_tok"],
                                    "tokens_per_s": round(timing["_tok"] / el), "supervised_targets_per_s": round(timing["_tgt"] / el),
                                    "step_s": round(el / n_up, 3), "host_input_s_per_update": round(timing["_in"] / n_up, 4),
                                    "batch_per_chip": args.batch, "accum": args.accum, "compile_count": compile_count()}
                    mem_samples["after10" if n_done == 11 else "steady"] = x.memory()
                    x.print0("timing", span, timing[span])
                timing["_t"], timing["_tok"], timing["_tgt"], timing["_in"] = time.time(), 0, 0, 0.0
            elif "_t" in timing:
                timing["_tok"] += n_tok
                timing["_tgt"] += meta["global_valid"]
                timing["_in"] += t_in
            if u % args.log_every == 0 or u == order.updates:
                tot = (x.all_reduce_sum(acc_loss) / x.world / acc_n).item()
                nb = x.all_reduce_sum(bad).item()
                if nb or not math.isfinite(tot):
                    raise SystemExit(f"non-finite loss or gradient at update {u}")
                row = {"phase": ph["name"], "update": u, "of": order.updates, "loss": round(tot, 4), "lr": lr,
                       "grad_norm": round(float(norm.item()), 4), "tokens": counters["nonpad_tokens"],
                       "elapsed_s": round(time.time() - T_START), "phase_tok_s": round(pc["nonpad_tokens"] / max(1e-9, time.time() - t_phase))}
                log.append(row)
                x.print0(json.dumps(row))
                acc_loss = torch.zeros((), device=x.device)
                acc_n = 0
                if x.rank == 0:
                    (out / "train_log.jsonl").open("a").write(json.dumps(row) + "\n")
            if u % ph.get("eval_every", args.eval_every) == 0 or u == order.updates:
                ev = evaluate_heldout(x, eng, args, plan)
                x.print0("eval", json.dumps(ev))
                bpbs = [v["bits_per_byte"] for k, v in ev.items() if k.startswith("heldout")]
                metric = ev["sft.dev"]["loss"] if ph["name"] != "pretrain" else sum(bpbs) / max(1, len(bpbs))
                key = f"best_{ph['name']}"
                if x.rank == 0:
                    (out / "eval_log.jsonl").open("a").write(json.dumps({"phase": ph["name"], "update": u, **ev}) + "\n")
                    if metric < counters.get(key, float("inf")):
                        counters[key] = metric
                        snap = out / "snapshots"
                        snap.mkdir(exist_ok=True)
                        torch.save({k2: v.cpu() for k2, v in eng.model.state_dict().items()}, snap / f".best-{ph['name']}.tmp")
                        os.replace(snap / f".best-{ph['name']}.tmp", snap / f"best-{ph['name']}.pt")
                        (snap / f"best-{ph['name']}.json").write_text(json.dumps({"update": u, "metric": metric}))
                x.barrier("best")
            if ph.get("snapshots") and u % max(1, order.updates // ph["snapshots"]) == 0 and u < order.updates:
                if x.rank == 0:
                    snap = out / "snapshots"
                    snap.mkdir(exist_ok=True)
                    torch.save({k2: v.cpu() for k2, v in eng.model.state_dict().items()}, snap / f"{ph['name']}-u{u:05d}.pt")
                x.barrier("snapshot")
            # watchdog: one coordinated decision every 20 updates
            if u % 20 == 0 or u == order.updates:
                want = 1.0 if (x.rank == 0 and time.time() > deadline) else 0.0
                periodic = 1.0 if (x.rank == 0 and time.time() - last_ck > plan["checkpoint"]["every_minutes"] * 60) else 0.0
                dec = x.all_reduce_sum(torch.tensor([want, periodic], device=x.device)).cpu().tolist()
                if dec[0] > 0:
                    x.print0("deadline reached: saving and stopping")
                    save()
                    stop = True
                    break
                if dec[1] > 0:
                    save()
                    last_ck = time.time()
        if stop:
            break
        # phase finished: save, snapshot weights for selection, move on
        save()
        if x.rank == 0:
            snap = out / "snapshots"
            snap.mkdir(exist_ok=True)
            torch.save({k: v.cpu() for k, v in eng.model.state_dict().items()}, snap / f"{ph['name']}-end.pt")
        x.barrier("snap")
        pi += 1
        u = 0
        last_ck = time.time()
    report["timing"] = {k: v for k, v in timing.items() if not k.startswith("_")}
    report["memory"] = mem_samples
    report["counters"] = counters
    report["finished"] = pi >= len(phases)
    report["fallback_ops"] = fallback_ops()
    report["compile_count"] = compile_count()
    write_rank("mem", x.rank, {"rank": x.rank, "device": str(x.device), "samples": mem_samples, "end": x.memory(),
                               "updates": counters["by_phase"]})
    report["memory_by_rank"] = collect(x, "mem")
    return report


def evaluate_heldout(x, eng, args, plan):
    """Bits per byte on each held-out prose source and loss on dialogue dev targets; each rank takes a
    disjoint slice, padded rows carry no weight, every row counted once."""
    import torch
    import data2
    man = data2.load_manifest(args.data)
    tb = torch.tensor(man["token_bytes"], dtype=torch.float32, device=x.device)
    res = {}
    names = sorted(k for k in man["packed"] if k.startswith("heldout.dev.")) + ["sft.dev"]
    eng.model.eval()
    with torch.no_grad():
        for name in names:
            arr = data2.Arrays(args.data, name)
            n = min(arr.rows, plan["eval"]["heldout_rows_per_source"] if name.startswith("heldout") else plan["eval"]["sft_dev_rows"])
            per = -(-n // x.world)
            idx = list(range(x.rank * per, min(n, (x.rank + 1) * per)))
            nats = torch.zeros((), device=x.device)
            byts = torch.zeros((), device=x.device)
            cnt = torch.zeros((), device=x.device)
            for i in range(0, per, 4):
                sel = idx[i:i + 4]
                real = len(sel)
                sel = (sel + [0] * 4)[:4] if sel else [0] * 4
                tok, seg, msk = data2.gather({name: arr}, [(name, j) for j in sel])
                b = data2.make_batch(tok, seg, msk, 1.0)
                b["w"][real:] = 0
                d = eng.to_dev(b)
                _, raw, _ = eng.forward_loss(d)
                w = d["w"].reshape(-1)
                nats = nats + raw
                byts = byts + (tb[d["tgt"].reshape(-1)] * (w > 0)).sum()
                cnt = cnt + (w > 0).sum()
            nats, byts, cnt = (x.all_reduce_sum(t) for t in (nats, byts, cnt))
            x.sync()
            nv, bv, cv = nats.item(), byts.item(), cnt.item()
            res[name] = {"loss": round(nv / max(cv, 1), 4), "targets": int(cv)}
            if name.startswith("heldout"):
                res[name]["bits_per_byte"] = round(nv / math.log(2) / max(bv, 1), 4)
    eng.model.train()
    return res


# ----------------------------------------------------------------------------------------- main
def worker(*a):
    args = a[-1]  # torch_xla.launch and xmp.spawn differ in whether they pass the process index
    import torch
    x = X()
    plan = json.loads((HERE / "plan.json").read_text())
    report = {"stage": args.stage, "rank": x.rank, "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    if x.rank == 0:
        import torch_xla
        vers = {"python": sys.version.split()[0], "torch": torch.__version__, "torch_xla": torch_xla.__version__}
        try:
            import importlib.metadata as md
            for pkg in ("libtpu", "libtpu-nightly", "jax", "jaxlib", "numpy"):
                try:
                    vers[pkg] = md.version(pkg)
                except md.PackageNotFoundError:
                    pass
        except Exception:  # noqa: BLE001
            pass
        report["versions"] = vers
        x.print0("versions", vers)
    try:
        if args.stage == "check":
            stage_check(x, args, plan, report)
        else:
            stage_train(x, args, plan, report)
        report["ok"] = True
    except BaseException as e:
        report["ok"] = False
        report["error"] = f"{type(e).__name__}: {str(e)[:500]}"
        report["traceback_tail"] = traceback.format_exc()[-1500:]
        print(f"rank {x.rank} FAILED: {report['error']}", flush=True)
        if x.rank == 0:
            (Path(args.out) / f"{args.stage}_report.json").write_text(json.dumps(report, indent=1, default=str))
        raise
    report["seconds"] = round(time.time() - T_START)
    if x.rank == 0:
        (Path(args.out) / f"{args.stage}_report.json").write_text(json.dumps(report, indent=1, default=str))
        x.print0("report written")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["check", "train"], required=True)
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--accum", type=int, default=2)
    ap.add_argument("--attn", default="sdpa", choices=["sdpa", "flash"])
    ap.add_argument("--max-hours", type=float, default=9.0)
    ap.add_argument("--log-every", type=int, default=50)
    ap.add_argument("--eval-every", type=int, default=1000)
    args = ap.parse_args()
    import torch_xla
    if hasattr(torch_xla, "launch"):
        torch_xla.launch(worker, args=(args,))
    else:
        import torch_xla.distributed.xla_multiprocessing as xmp
        xmp.spawn(worker, args=(args,), nprocs=None)


if __name__ == "__main__":
    main()
