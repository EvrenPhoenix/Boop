"""Boop 2 trainer for Kaggle GPU T4 x2 (PyTorch, one data-parallel replica per GPU, NCCL).

    torchrun --standalone --nproc_per_node 2 training/boop-2/gpu_train.py --data DATA --out /kaggle/working

The owner moved Boop 2 training from TPU v5e-8 to the two T4 GPUs on 17 December 2026. The model,
data order, optimiser, schedule, checkpoint format and phase logic are the same as the TPU trainer
(xla_train.py, whose stage_train and evaluate_heldout are reused unchanged); what differs is the
device layer:

* T4 has no bfloat16, so forward matmuls run under float16 autocast with dynamic loss scaling.
  Master weights, optimiser state, RMSNorm, RoPE, softmax statistics and the loss stay float32.
  An update whose gradients overflow is skipped and the scale halved; the scale doubles after a run
  of clean updates. Both ranks see the same all-reduced gradients, so they always agree.
* Gradients are averaged with one flattened float32 NCCL all-reduce per update.

Every session first proves the set-up (two T4s and nothing else, all-reduce, identical start, the
loss normalisation against a single-device reference, float16 against float32, replicas staying
equal, exact checkpoint reload and rejection of a corrupted checkpoint), then times eager and
compiled execution on throw-away updates and trains with the faster one. No other hardware is ever
used: if the GPUs are not two T4s the run stops.
"""

import argparse
import functools
import json
import math
import os
import shutil
import sys
import time
import traceback
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

import xla_train as XT  # noqa: E402  (device-independent parts of the TPU trainer)
import data2  # noqa: E402
import ckpt  # noqa: E402


# ------------------------------------------------------------------------------- device layer
class G:
    """The subset of the XLA wrapper that stage_train uses, over torch.distributed + CUDA."""

    def __init__(self):
        import datetime
        import torch
        import torch.distributed as dist
        self.torch, self.dist = torch, dist
        # Kaggle's two T4s sit on PCIe without NVLink; route NCCL through host shared memory rather than
        # trusting peer-to-peer access inside the VM (a hang here would cost the whole session).
        os.environ.setdefault("NCCL_P2P_DISABLE", "1")
        self.local = int(os.environ["LOCAL_RANK"])
        torch.cuda.set_device(self.local)
        dist.init_process_group("nccl", timeout=datetime.timedelta(minutes=20))
        self.rank, self.world = dist.get_rank(), dist.get_world_size()
        self.device = torch.device("cuda", self.local)
        self.xm = None

    def sync(self):
        pass

    def wait(self):
        self.torch.cuda.synchronize(self.device)

    def barrier(self, tag):
        self.dist.barrier()

    def _reduce(self, t, op):
        t = t.detach().clone().to(self.device)
        self.dist.all_reduce(t, op=op)
        return t

    def all_reduce_sum(self, t):
        return self._reduce(t, self.dist.ReduceOp.SUM)

    def all_reduce_max(self, t):
        return self._reduce(t, self.dist.ReduceOp.MAX)

    def all_gather(self, t):
        t = t.detach().contiguous().to(self.device)
        out = [self.torch.empty_like(t) for _ in range(self.world)]
        self.dist.all_gather(out, t)
        return self.torch.cat(out, 0)

    def print0(self, *a):
        if self.rank == 0:
            print(f"[{time.time() - XT.T_START:8.1f}s]", *a, flush=True)

    def memory(self):
        t = self.torch.cuda
        free, total = t.mem_get_info(self.device)
        return {"used_bytes": int(total - free), "total_bytes": int(total), "allocated_bytes": int(t.memory_allocated(self.device)),
                "peak_bytes": int(t.max_memory_allocated(self.device)), "reserved_bytes": int(t.memory_reserved(self.device)),
                "used_percent": round(100 * (total - free) / total, 1)}


ENGINES = []


class GpuEngine(XT.Engine):
    """XT.Engine with float16 autocast, dynamic loss scaling and an NCCL gradient average."""

    def __init__(self, x, plan, attn="sdpa", compiled=False):
        super().__init__(x, plan, attn="sdpa")
        import torch
        g = plan["gpu"]["loss_scale"]
        self.scale, self.growth_every, self.max_scale = float(g["initial"]), g["growth_every"], float(g["max"])
        self.clean, self.skipped, self.consecutive_skips = 0, 0, 0
        self.compiled = compiled
        self._fn = torch.compile(self._loss, dynamic=False) if compiled else self._loss
        self.check_mode = False  # float32, scale 1: used by the reference checks
        ENGINES.append(self)

    def set_attention(self, kind):
        from boop import model2
        self.attn = "sdpa"
        self.model.attn_fn = model2.sdpa_attention

    def _loss(self, ids, pos, seg, tgt, w, autocast):
        t = self.torch
        F = t.nn.functional
        from boop.model2 import segment_mask
        mask = segment_mask(seg)
        ctx = t.autocast("cuda", dtype=t.float16) if autocast else XT._null()
        with ctx:
            h, _ = self.model.hidden(ids.long(), pos, seg, mask=mask)
            logits = self.model.logits(h)
        ce = F.cross_entropy(logits.float().reshape(-1, logits.shape[-1]), tgt.reshape(-1), reduction="none")
        w = w.reshape(-1)
        return (ce * w).sum(), (ce * (w > 0)).sum()

    def forward_loss(self, b, autocast=True):
        autocast = autocast and not self.check_mode
        fn = self._fn if (self.torch.is_grad_enabled() and autocast) else self._loss
        loss, raw = fn(b["ids"], b["pos"], b["seg"], b["tgt"], b["w"], autocast)
        return loss, raw, (self.torch.float16 if autocast else self.torch.float32)

    def micro(self, b, autocast=True):
        loss, raw, _ = self.forward_loss(b, autocast)
        s = 1.0 if self.check_mode else self.scale
        (loss * s).backward()
        return loss.detach(), raw.detach()

    def averaged_gradients(self):
        """All-reduce, average and unscale the gradients in place; returns the flat buffer."""
        t = self.torch
        ps = list(self.model.parameters())
        buf = t.cat([p.grad.reshape(-1) for p in ps])
        self.x.dist.all_reduce(buf)
        buf.mul_(1.0 / (self.x.world * (1.0 if self.check_mode else self.scale)))
        o = 0
        for p in ps:
            n = p.numel()
            p.grad.copy_(buf[o:o + n].view_as(p.grad))
            o += n
        return buf

    def update(self, lr):
        t = self.torch
        buf = self.averaged_gradients()
        norm = buf.norm()
        del buf
        if not bool(t.isfinite(norm).item()):
            # float16 overflow: skip this update on every rank (they share the reduced gradients)
            for p in self.model.parameters():
                p.grad.zero_()
            self.skipped += 1
            self.consecutive_skips += 1
            self.scale /= 2.0
            self.clean = 0
            if self.consecutive_skips > 24 or self.scale < 1.0:
                raise SystemExit(f"loss scale collapsed to {self.scale} after {self.consecutive_skips} overflowing updates")
            self.x.print0(f"float16 overflow: update skipped, loss scale now {self.scale:g} ({self.skipped} skipped in total)")
            return t.zeros((), device=self.x.device)
        self.consecutive_skips = 0
        self.clean += 1
        if self.clean % self.growth_every == 0 and self.scale < self.max_scale:
            self.scale *= 2.0
        coef = t.clamp(self.clip / (norm + 1e-6), max=1.0)
        for p in self.model.parameters():
            p.grad.mul_(coef)
        hp = t.tensor(self.opt.hyper(lr), dtype=t.float32, device=self.x.device)
        self.opt.step(hp)
        for p in self.model.parameters():
            p.grad.zero_()
        return norm

    def state(self, progress, fingerprints, rng_by_rank):
        s = super().state(progress, fingerprints, rng_by_rank)
        s["loss_scale"] = {"scale": self.scale, "clean": self.clean, "skipped": self.skipped}
        return s

    def load(self, st):
        super().load(st)
        ls = st.get("loss_scale")
        if ls:
            self.scale, self.clean, self.skipped = float(ls["scale"]), int(ls["clean"]), int(ls["skipped"])


class Prefetch:
    """Builds the next update's micro-batches on a host thread while the GPUs work on this one.
    The result for update u is identical to data2.update_batches(u); only the timing changes."""

    def __init__(self, fn):
        self.fn, self.pool, self.key, self.fut = fn, ThreadPoolExecutor(1), None, None

    def __call__(self, arrays, order, u, rank, world, accum):
        name = order.phase["name"]
        key = (id(order), name, u, rank, world, accum)
        if self.fut is not None and self.key == key:
            res = self.fut.result()
        else:
            if self.fut is not None:
                self.fut.result()
            res = self.fn(arrays, order, u, rank, world, accum)
        if u + 1 < order.updates:
            self.key = (id(order), name, u + 1, rank, world, accum)
            self.fut = self.pool.submit(self.fn, arrays, order, u + 1, rank, world, accum)
        else:
            self.key, self.fut = None, None
        return res


# --------------------------------------------------------------------------------------- checks
def agree(x, ok, what):
    """Raise on every rank if the check failed on any rank."""
    import torch
    bad = x.all_reduce_sum(torch.tensor([0.0 if ok else 1.0], device=x.device)).item()
    if bad:
        raise SystemExit(f"check failed: {what}")


def gpu_check(x, args, plan, report):
    import torch
    t0 = time.time()
    rep = {}
    name = torch.cuda.get_device_name(x.device)
    cap = torch.cuda.get_device_capability(x.device)
    XT.write_rank("dev", x.rank, {"rank": x.rank, "local": x.local, "name": name, "capability": list(cap),
                                  "total_bytes": torch.cuda.get_device_properties(x.device).total_memory})
    devs = XT.collect(x, "dev")
    if x.rank == 0:
        rep["devices"] = devs
    agree(x, x.world == 2 and "T4" in name and torch.cuda.device_count() == 2,
          f"expected exactly two Tesla T4 GPUs, rank {x.rank} sees {name} (world {x.world}, {torch.cuda.device_count()} visible)")
    s = x.all_reduce_sum(torch.tensor([float(x.rank + 1)], device=x.device)).item()
    agree(x, s == 3.0, f"all-reduce sum {s} != 3")
    rep["all_reduce_sum"] = s
    # attention kernels available for this GPU
    try:
        from torch.nn.attention import SDPBackend, sdpa_kernel
        q = torch.randn(2, 12, 1024, 64, device=x.device, dtype=torch.float16)
        m = torch.ones(2, 1, 1024, 1024, device=x.device, dtype=torch.bool).tril()
        with sdpa_kernel([SDPBackend.EFFICIENT_ATTENTION]):
            torch.nn.functional.scaled_dot_product_attention(q, q, q, attn_mask=m)
        rep["sdpa_memory_efficient_with_mask"] = True
    except Exception as e:  # noqa: BLE001
        rep["sdpa_memory_efficient_with_mask"] = f"no ({type(e).__name__})"

    eng = GpuEngine(x, plan)
    c = eng.checksum()
    allc = x.all_gather(c[None]).cpu().numpy()
    agree(x, np.array_equal(allc[0], allc[1]), "replicas start from different weights")
    rep["init_checksum"] = allc[0].tolist()

    # loss normalisation: 2 ranks x 2 rows with unequal masks vs one device on all 4 rows (float32)
    sft = data2.Arrays(args.data, "sft.train")
    pre = data2.Arrays(args.data, "pretrain.train")
    arrays = {"sft.train": sft, "pretrain.train": pre}
    refs = [("sft.train", 0), ("sft.train", 1), ("sft.train", 2), ("pretrain.train", 0)]
    tok, seg, msk = data2.gather(arrays, refs)
    Gv = int(data2.valid_targets(seg, msk).sum())
    eng.check_mode = True
    eng.micro(eng.to_dev(data2.make_batch(tok, seg, msk, 1.0 / Gv)))
    ref = torch.cat([p.grad.reshape(-1) for p in eng.model.parameters()]).clone()
    for p in eng.model.parameters():
        p.grad.zero_()
    sl = slice(2 * x.rank, 2 * x.rank + 2)
    eng.micro(eng.to_dev(data2.make_batch(tok[sl], seg[sl], msk[sl], x.world / Gv)))
    got = eng.averaged_gradients().clone()
    for p in eng.model.parameters():
        p.grad.zero_()
    rel = ((got - ref).norm() / ref.norm()).item()
    rep["normalisation_rel_diff"] = rel
    rep["normalisation_targets"] = Gv
    agree(x, rel < 1e-4 and ref.norm().item() > 0, f"averaged gradient differs from the single-device reference (rel {rel:.2e})")
    del ref, got
    # float16 autocast against float32 on the same rows
    with torch.no_grad():
        b = eng.to_dev(data2.make_batch(tok, seg, msk, 1.0 / Gv))
        l32 = eng.forward_loss(b, autocast=False)[0].item()
        eng.check_mode = False
        l16 = eng.forward_loss(b, autocast=True)[0].item()
    rep["loss_fp32"], rep["loss_fp16"] = l32, l16
    agree(x, abs(l16 - l32) / l32 < 5e-3 and math.isfinite(l16), f"float16 loss {l16} vs float32 {l32}")

    # three real updates keep the replicas identical; then exact save and reload
    order = data2.PhaseOrder(plan["phases"][0], arrays, plan["data_seed"], plan["global_rows_per_update"])
    accum = plan["global_rows_per_update"] // x.world // args.batch
    losses = []
    for u in range(3):
        mbs, meta = data2.update_batches(arrays, order, u, x.rank, x.world, accum)
        if u == 0:
            XT.write_rank("rows", x.rank, meta["rows"])
        ls = sum(eng.micro(eng.to_dev(m))[0] for m in mbs)
        n = eng.update(XT.lr_at(order.phase, u, order.updates))
        losses.append(x.all_reduce_sum(ls).item() / x.world)
        agree(x, bool(torch.isfinite(n).item()) and n.item() > 0, f"update {u}: gradient norm {n.item()}")
    rows = XT.collect(x, "rows")
    if x.rank == 0:
        disjoint = not (set(rows[0]) & set(rows[1])) and len(rows[0]) == len(rows[1]) > 0
    else:
        disjoint = True
    agree(x, disjoint, "ranks did not read disjoint rows")
    c = x.all_gather(eng.checksum()[None]).cpu().numpy()
    agree(x, np.array_equal(c[0], c[1]), f"replicas diverged after 3 updates: {c.tolist()}")
    rep["first_losses"] = losses
    rep["after3_checksum"] = c[0].tolist()
    ck = Path("/tmp/boop2-check-ckpt")
    fp = {"plan_sha256": "check", "tokenizer_sha256": "check", "data_sha256": "check", "model": "boop-2"}
    if x.rank == 0:
        shutil.rmtree(ck, ignore_errors=True)
        ckpt.save(eng.state({"phase_index": 0, "update": 3, "counters": {}}, fp, {}), ck, 0, 3, fp, keep=2)
    x.barrier("ck-saved")
    st, meta = ckpt.load_best_available([ck], fp, log=lambda *a: None)
    eng2 = GpuEngine(x, plan)
    eng2.load(st)
    del st
    same = torch.equal(eng.checksum(), eng2.checksum()) and eng2.opt.steps == eng.opt.steps and eng2.scale == eng.scale
    agree(x, same, "reloaded checkpoint differs from the live weights")
    nxt = []
    for e in (eng, eng2):
        mbs, _ = data2.update_batches(arrays, order, 3, x.rank, x.world, accum)
        ls = sum(e.micro(e.to_dev(m))[0] for m in mbs)
        e.update(XT.lr_at(order.phase, 3, order.updates))
        nxt.append((x.all_reduce_sum(ls).item() / x.world, e.checksum().cpu().numpy()))
    drift = float(np.abs(nxt[0][1] - nxt[1][1]).max() / max(1e-9, np.abs(nxt[0][1]).max()))
    rep["reload_next_loss"] = [nxt[0][0], nxt[1][0]]
    rep["reload_next_checksum_rel"] = drift
    agree(x, abs(nxt[0][0] - nxt[1][0]) <= 1e-6 * abs(nxt[0][0]) and drift < 1e-5, f"next update after reload differs ({nxt[0][0]} vs {nxt[1][0]}, {drift:.2e})")
    if x.rank == 0:
        bad = Path("/tmp/boop2-check-bad")
        shutil.rmtree(bad, ignore_errors=True)
        shutil.copytree(ck, bad)
        p = next(bad.glob("ckpt-*.pt"))
        with open(p, "r+b") as f:
            f.seek(p.stat().st_size // 2)
            byte = f.read(1)
            f.seek(-1, 1)
            f.write(bytes([byte[0] ^ 0xFF]))
        msgs = []
        st, _ = ckpt.load_best_available([bad], fp, log=msgs.append)
        rejected = st is None and any("checksum" in m for m in msgs)
        shutil.rmtree(bad, ignore_errors=True)
        shutil.rmtree(ck, ignore_errors=True)
    else:
        rejected = True
    agree(x, rejected, "a corrupted checkpoint was not rejected")
    rep["corrupt_checkpoint_rejected"] = True
    del eng, eng2
    torch.cuda.empty_cache()
    rep["seconds"] = round(time.time() - t0, 1)
    return rep


def calibrate(x, args, plan):
    """Time eager and compiled execution on throw-away updates; all work here is discarded."""
    import torch
    arrays = {"pretrain.train": data2.Arrays(args.data, "pretrain.train")}
    order = data2.PhaseOrder(plan["phases"][0], arrays, plan["data_seed"], plan["global_rows_per_update"])
    res = []
    for b, compiled in plan["gpu"]["candidates"]:
        accum = plan["global_rows_per_update"] // x.world // b
        torch.cuda.reset_peak_memory_stats(x.device)
        err = None
        try:
            eng = GpuEngine(x, plan, compiled=compiled)
            r = XT.time_updates(x, eng, arrays, order, b, accum, 0, 2, 4)
        except Exception as e:  # noqa: BLE001  (deterministic on both ranks: same code and shapes)
            err = f"{type(e).__name__}: {str(e)[:300]}"
            r = None
        eng = None
        torch.cuda.empty_cache()
        ok = x.all_reduce_sum(torch.tensor([0.0 if err is None else 1.0], device=x.device)).item() == 0
        res.append({"batch_per_gpu": b, "accum": accum, "compiled": compiled, "ok": ok, "error": err, **(r or {})})
        x.print0("calibration", json.dumps(res[-1]))
    good = [r for r in res if r["ok"]]
    if not good:
        raise SystemExit("no execution mode worked on the T4s")
    best = max(good, key=lambda r: r["tokens_per_s"])
    return res, best


# ----------------------------------------------------------------------------------------- main
def main(argv=None, device_layer=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--max-hours", type=float, default=12.0)
    ap.add_argument("--log-every", type=int, default=50)
    ap.add_argument("--eval-every", type=int, default=1000)
    ap.add_argument("--skip-check", action="store_true", help="resumed sessions: environment checks only")
    ap.add_argument("--require-resume", action="store_true", help="refuse to start from scratch")
    ap.add_argument("--mode", choices=["auto", "eager", "compiled"], default="auto")
    ap.add_argument("--plan", default=str(HERE / "plan.json"), help="host smoke tests only")
    args = ap.parse_args(argv)
    args.stage, args.attn = "gpu-train", "sdpa"
    import torch
    x = (device_layer or G)()
    plan = json.loads(Path(args.plan).read_text())
    run_plan = dict(plan, session=plan["gpu"]["session"])
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    report = {"stage": "gpu-train", "rank": x.rank, "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "hardware_note": plan["gpu"]["hardware"]}
    if x.rank == 0:
        vers = {"python": sys.version.split()[0], "torch": torch.__version__, "cuda": torch.version.cuda,
                "nccl": ".".join(map(str, torch.cuda.nccl.version())), "numpy": np.__version__}
        report["versions"] = vers
        x.print0("versions", vers)
    # the deterministic data order does not depend on timing, so prefetching is safe
    data2.update_batches = Prefetch(data2.update_batches)
    XT.fallback_ops = lambda: []
    XT.compile_count = lambda: None
    try:
        if args.require_resume:
            fpd = {"plan_sha256": XT.fingerprint_files([HERE / "plan.json"]),
                   "tokenizer_sha256": data2.load_manifest(args.data)["tokenizer"]["sha256"],
                   "data_sha256": XT.fingerprint_files([Path(args.data) / "SHA256SUMS.txt"]), "model": "boop-2"}
            have = [m for m in ckpt.candidates([out / "checkpoints", Path("/kaggle/input")]) if ckpt.compatible(m, fpd)]
            agree(x, bool(have), "no compatible checkpoint to resume from")
        if args.skip_check:
            report["check"] = {"skipped": True}
            s = x.all_reduce_sum(torch.tensor([float(x.rank + 1)], device=x.device)).item()
            agree(x, s == 3.0 and x.world == 2 and "T4" in torch.cuda.get_device_name(x.device), "environment")
        else:
            report["check"] = gpu_check(x, args, plan, report)
            x.print0("check passed", json.dumps(report["check"], default=str)[:1500])
        if args.mode == "auto":
            cal, best = calibrate(x, args, plan)
            report["calibration"] = cal
        else:
            best = {"batch_per_gpu": args.batch, "compiled": args.mode == "compiled"}
        args.batch = best["batch_per_gpu"]
        args.accum = plan["global_rows_per_update"] // x.world // args.batch
        report["chosen"] = {"batch_per_gpu": args.batch, "accum": args.accum, "compiled": best["compiled"]}
        x.print0("chosen", report["chosen"])
        torch.cuda.reset_peak_memory_stats(x.device)
        XT.Engine = functools.partial(GpuEngine, compiled=best["compiled"])
        ENGINES.clear()
        XT.stage_train(x, args, run_plan, report)
        e = ENGINES[-1]
        report["loss_scale"] = {"final": e.scale, "skipped_updates": e.skipped}
        report["ok"] = True
    except BaseException as e:
        report["ok"] = False
        report["error"] = f"{type(e).__name__}: {str(e)[:500]}"
        report["traceback_tail"] = traceback.format_exc()[-1500:]
        print(f"rank {x.rank} FAILED: {report['error']}", flush=True)
        if x.rank == 0:
            out.mkdir(parents=True, exist_ok=True)
            (out / "gpu-train_report.json").write_text(json.dumps(report, indent=1, default=str))
        raise
    report["seconds"] = round(time.time() - XT.T_START)
    if x.rank == 0:
        (out / "gpu-train_report.json").write_text(json.dumps(report, indent=1, default=str))
        x.print0("report written")
    x.dist.destroy_process_group()


if __name__ == "__main__":
    main()
