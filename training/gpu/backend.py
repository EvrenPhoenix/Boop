"""GPU back-end for Boop training: PyTorch + CUDA, one data-parallel replica per GPU over NCCL.

Target: Kaggle GPU T4 x2 (configs/gpu/t4x2.json). T4 (Turing, sm_75) has no bfloat16, so forward
matmuls run under float16 autocast with dynamic loss scaling; master weights, optimiser state, norms,
RoPE, softmax statistics and the loss stay float32. An update whose all-reduced gradients overflow is
skipped on every rank (they share the reduced gradients) and the scale halved; the scale doubles after
a run of clean updates. Gradients are averaged with one flattened float32 NCCL all-reduce per update.
Attention uses torch's scaled_dot_product_attention with a boolean segment mask, which the
memory-efficient kernel serves on Turing.
"""

import json
import math
import os
import shutil
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from training.common import checkpoint as ckpt
from training.common import data as D
from training.common import loop
from training.common.engine import Engine
from training.common.optim import lr_at


class G:
    """Device, ranks and collectives over torch.distributed + CUDA (launched by torchrun)."""

    def __init__(self, plan):
        import datetime
        import torch
        import torch.distributed as dist
        self.torch, self.dist, self.plan = torch, dist, plan
        for k, v in plan["hardware"].get("nccl_env", {}).items():
            os.environ.setdefault(k, v)
        self.local = int(os.environ["LOCAL_RANK"])
        torch.cuda.set_device(self.local)
        self.device = torch.device("cuda", self.local)
        dist.init_process_group("nccl", timeout=datetime.timedelta(minutes=20), device_id=self.device)
        self.rank, self.world = dist.get_rank(), dist.get_world_size()
        self.engine_options = {"compiled": False}

    def versions(self):
        t = self.torch
        return {"torch": t.__version__, "cuda": t.version.cuda, "nccl": ".".join(map(str, t.cuda.nccl.version())),
                "numpy": np.__version__}

    def make_engine(self, plan):
        return GpuEngine(self, plan, **self.engine_options)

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
            print(f"[{time.time() - loop.T_START:8.1f}s]", *a, flush=True)

    def memory(self):
        c = self.torch.cuda
        free, total = c.mem_get_info(self.device)
        return {"used_bytes": int(total - free), "total_bytes": int(total), "allocated_bytes": int(c.memory_allocated(self.device)),
                "peak_bytes": int(c.max_memory_allocated(self.device)), "reserved_bytes": int(c.memory_reserved(self.device)),
                "used_percent": round(100 * (total - free) / total, 1)}

    def matmul_precision(self, level):
        """Float32 matmuls stay full precision at every level: TF32 does not exist on Turing, and is
        kept off in case the same code runs on a newer GPU."""
        self.torch.backends.cuda.matmul.allow_tf32 = False

    def close(self):
        self.dist.destroy_process_group()


class GpuEngine(Engine):
    def __init__(self, x, plan, compiled=False):
        super().__init__(x, plan)
        import torch
        g = plan["hardware"]["loss_scale"]
        self.scale, self.growth_every, self.max_scale = float(g["initial"]), g["growth_every"], float(g["max"])
        self.clean, self.skipped, self.consecutive_skips = 0, 0, 0
        self.compiled = compiled
        self._fn = torch.compile(self._loss, dynamic=False) if compiled else self._loss
        self._grad_scale = None  # scale the current gradients carry (1.0 for float32 reference work)

    @property
    def loss_multiplier(self):
        return self.scale

    def autocast(self):
        return self.torch.autocast("cuda", dtype=self.torch.float16)

    def _loss(self, ids, pos, seg, tgt, w, autocast):
        return Engine.forward_loss(self, {"ids": ids, "pos": pos, "seg": seg, "tgt": tgt, "w": w}, autocast)[:2]

    def forward_loss(self, b, autocast=True):
        t = self.torch
        fn = self._fn if (t.is_grad_enabled() and autocast) else self._loss
        loss, raw = fn(b["ids"], b["pos"], b["seg"], b["tgt"], b["w"], autocast)
        return loss, raw, (t.float16 if autocast else t.float32)

    def micro(self, b, autocast=True):
        s = self.scale if autocast else 1.0
        if self._grad_scale not in (None, s):
            raise RuntimeError("mixing scaled and unscaled micro-batches in one update")
        self._grad_scale = s
        return super().micro(b, autocast)

    def reduce_gradients(self):
        """All-reduce, average and unscale in place."""
        t = self.torch
        ps = list(self.model.parameters())
        buf = t.cat([p.grad.reshape(-1) for p in ps])
        self.x.dist.all_reduce(buf)
        buf.mul_(1.0 / (self.x.world * (self._grad_scale or 1.0)))
        o = 0
        for p in ps:
            n = p.numel()
            p.grad.copy_(buf[o:o + n].view_as(p.grad))
            o += n
        self._grad_scale = None

    def accept(self, norm):
        if bool(self.torch.isfinite(norm).item()):
            self.consecutive_skips = 0
            self.clean += 1
            if self.clean % self.growth_every == 0 and self.scale < self.max_scale:
                self.scale *= 2.0
            return True
        self.skipped += 1
        self.consecutive_skips += 1
        self.scale /= 2.0
        self.clean = 0
        self.x.print0(f"float16 overflow: update skipped, loss scale now {self.scale:g} ({self.skipped} skipped in total)")
        if self.consecutive_skips > 24 or self.scale < 1.0:
            raise SystemExit(f"loss scale collapsed to {self.scale} after {self.consecutive_skips} overflowing updates")
        return False

    def extra_state(self):
        return {"loss_scale": {"scale": self.scale, "clean": self.clean, "skipped": self.skipped}}

    def load_extra_state(self, st):
        ls = st.get("loss_scale")
        if ls:  # a TPU checkpoint has none: keep the configured initial scale
            self.scale, self.clean, self.skipped = float(ls["scale"]), int(ls["clean"]), int(ls["skipped"])

    def log_extras(self):
        return {"loss_scale": self.scale, "skipped": self.skipped}

    def report_extras(self):
        return {"loss_scale": {"final": self.scale, "skipped_updates": self.skipped}, "compiled": self.compiled}


class Prefetch:
    """Builds the next update's micro-batches on a host thread while the GPUs work on this one.
    The result for update u is identical to data.update_batches(u); only the timing changes."""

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


def install_prefetch():
    if not isinstance(D.update_batches, Prefetch):
        D.update_batches = Prefetch(D.update_batches)


# --------------------------------------------------------------------------------------- checks
def device_identity(x):
    """Exactly the configured GPUs, nothing else (no hardware fallback)."""
    import torch
    h = x.plan["hardware"]
    name = torch.cuda.get_device_name(x.device)
    ok = x.world == h["devices"] and torch.cuda.device_count() == h["devices"] and h["device_name_contains"] in name
    loop.agree(x, ok, f"expected {h['devices']} x {h['device_name_contains']}, rank {x.rank} sees {name} "
                      f"(world {x.world}, {torch.cuda.device_count()} visible)")
    s = x.all_reduce_sum(torch.tensor([float(x.rank + 1)], device=x.device)).item()
    loop.agree(x, s == x.world * (x.world + 1) / 2, f"all-reduce sum {s}")
    return name


def device_check(x, args, plan):
    """Numerical checks on the real GPUs; every engine made here is discarded."""
    import torch
    t0 = time.time()
    rep = {}
    name = device_identity(x)
    loop.write_rank("dev", x.rank, {"rank": x.rank, "name": name, "capability": list(torch.cuda.get_device_capability(x.device)),
                                    "total_bytes": torch.cuda.get_device_properties(x.device).total_memory})
    rep["devices"] = loop.collect(x, "dev")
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
    allc = x.all_gather(eng.checksum()[None]).cpu().numpy()
    loop.agree(x, np.array_equal(allc[0], allc[-1]), "replicas start from different weights")
    rep["init_checksum"] = allc[0].tolist()

    # loss normalisation: ranks x 2 rows with unequal masks vs one device on all rows (float32)
    arrays = {n: D.Arrays(args.data, n) for n in plan["data"]["train_arrays"]}
    dial = plan["data"]["train_arrays"][-1]
    prose = plan["data"]["train_arrays"][0]
    refs = [(dial, i) for i in range(2 * x.world - 1)] + [(prose, 0)]
    tok, seg, msk = D.gather(arrays, refs)
    Gv = int(D.valid_targets(seg, msk).sum())
    eng.micro(eng.to_dev(D.make_batch(tok, seg, msk, 1.0 / Gv)), autocast=False)
    eng._grad_scale = None
    ref = torch.cat([p.grad.reshape(-1) for p in eng.model.parameters()]).clone()
    eng.zero_grad()
    sl = slice(2 * x.rank, 2 * x.rank + 2)
    eng.micro(eng.to_dev(D.make_batch(tok[sl], seg[sl], msk[sl], x.world / Gv)), autocast=False)
    eng.reduce_gradients()
    got = torch.cat([p.grad.reshape(-1) for p in eng.model.parameters()])
    eng.zero_grad()
    rel = ((got - ref).norm() / ref.norm()).item()
    rep["normalisation_rel_diff"], rep["normalisation_targets"] = rel, Gv
    loop.agree(x, rel < 1e-4 and ref.norm().item() > 0, f"averaged gradient differs from the single-device reference (rel {rel:.2e})")
    del ref, got
    with torch.no_grad():
        b = eng.to_dev(D.make_batch(tok, seg, msk, 1.0 / Gv))
        l32 = eng.forward_loss(b, autocast=False)[0].item()
        l16 = eng.forward_loss(b, autocast=True)[0].item()
    rep["loss_fp32"], rep["loss_fp16"] = l32, l16
    loop.agree(x, abs(l16 - l32) / l32 < 5e-3 and math.isfinite(l16), f"float16 loss {l16} vs float32 {l32}")

    # three real updates keep the replicas identical; exact save and reload; corrupted file rejected
    order = D.PhaseOrder(plan["phases"][0], arrays, plan["data_seed"], plan["global_rows_per_update"])
    accum = plan["global_rows_per_update"] // x.world // args.batch
    losses = []
    for u in range(3):
        mbs, meta = D.update_batches(arrays, order, u, x.rank, x.world, accum)
        if u == 0:
            loop.write_rank("rows", x.rank, meta["rows"])
        ls = sum(eng.micro(eng.to_dev(mb))[0] for mb in mbs)
        n = eng.update(lr_at(order.phase, u, order.updates))
        losses.append(x.all_reduce_sum(ls).item() / x.world)
        loop.agree(x, bool(torch.isfinite(n).item()) and n.item() > 0, f"update {u}: gradient norm {n.item()}")
    rows = loop.collect(x, "rows")
    disjoint = True
    if x.rank == 0:
        flat = [r for rr in rows for r in rr]
        disjoint = len(flat) == len(set(flat)) == plan["global_rows_per_update"]
    loop.agree(x, disjoint, "ranks did not read disjoint rows covering the global batch")
    c = x.all_gather(eng.checksum()[None]).cpu().numpy()
    loop.agree(x, all(np.array_equal(c[0], ci) for ci in c), f"replicas diverged after 3 updates: {c.tolist()}")
    rep["first_losses"], rep["after3_checksum"] = losses, c[0].tolist()
    ck = Path("/tmp/boop-check-ckpt")
    fp = {"recipe_sha256": "check", "tokenizer_sha256": "check", "data_sha256": "check", "model": "check"}
    if x.rank == 0:
        shutil.rmtree(ck, ignore_errors=True)
        ckpt.save(eng.state({"phase_index": 0, "update": 3, "counters": {}}, fp, {}), ck, 0, 3, fp, keep=2)
    x.barrier("ck-saved")
    st, _ = ckpt.load_best_available([ck], fp, log=lambda *a: None)
    eng2 = GpuEngine(x, plan)
    eng2.load(st)
    del st
    same = torch.equal(eng.checksum(), eng2.checksum()) and eng2.opt.steps == eng.opt.steps and eng2.scale == eng.scale
    loop.agree(x, same, "reloaded checkpoint differs from the live weights")
    nxt = []
    for e in (eng, eng2):
        mbs, _ = D.update_batches(arrays, order, 3, x.rank, x.world, accum)
        ls = sum(e.micro(e.to_dev(mb))[0] for mb in mbs)
        e.update(lr_at(order.phase, 3, order.updates))
        nxt.append((x.all_reduce_sum(ls).item() / x.world, e.checksum().cpu().numpy()))
    drift = float(np.abs(nxt[0][1] - nxt[1][1]).max() / max(1e-9, np.abs(nxt[0][1]).max()))
    rep["reload_next_loss"], rep["reload_next_checksum_rel"] = [nxt[0][0], nxt[1][0]], drift
    loop.agree(x, abs(nxt[0][0] - nxt[1][0]) <= 1e-6 * abs(nxt[0][0]) and drift < 1e-5,
               f"next update after reload differs ({nxt[0][0]} vs {nxt[1][0]}, {drift:.2e})")
    rejected = True
    if x.rank == 0:
        rejected = corrupted_copy_rejected(ck, fp)
        shutil.rmtree(ck, ignore_errors=True)
    loop.agree(x, rejected, "a corrupted checkpoint was not rejected")
    rep["corrupt_checkpoint_rejected"] = True
    del eng, eng2
    torch.cuda.empty_cache()
    rep["seconds"] = round(time.time() - t0, 1)
    return rep


def corrupted_copy_rejected(ck, fp):
    bad = Path(str(ck) + "-bad")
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
    shutil.rmtree(bad, ignore_errors=True)
    return st is None and any("checksum" in m for m in msgs)


def calibrate(x, args, plan):
    """Time each configured (micro-batch, compiled) candidate on throw-away updates; keep the fastest."""
    import torch
    arrays = {n: D.Arrays(args.data, n) for n in plan["data"]["train_arrays"][:1]}
    order = D.PhaseOrder(plan["phases"][0], arrays, plan["data_seed"], plan["global_rows_per_update"])
    res = []
    for b, compiled in plan["hardware"]["candidates"]:
        accum = plan["global_rows_per_update"] // x.world // b
        torch.cuda.reset_peak_memory_stats(x.device)
        err, r = None, None
        try:
            r = loop.time_updates(x, GpuEngine(x, plan, compiled=compiled), arrays, order, b, accum, 0, 2, 4)
        except Exception as e:  # noqa: BLE001  (deterministic on every rank: same code and shapes)
            err = f"{type(e).__name__}: {str(e)[:300]}"
        torch.cuda.empty_cache()
        ok = x.all_reduce_sum(torch.tensor([0.0 if err is None else 1.0], device=x.device)).item() == 0
        res.append({"batch_per_gpu": b, "accum": accum, "compiled": compiled, "ok": ok, "error": err, **(r or {})})
        x.print0("calibration", json.dumps(res[-1]))
    good = [r for r in res if r["ok"]]
    if not good:
        raise SystemExit("no configured execution mode worked on these GPUs")
    return res, max(good, key=lambda r: r["tokens_per_s"])
