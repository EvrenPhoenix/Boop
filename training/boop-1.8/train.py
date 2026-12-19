"""Train Boop-1.8 on one machine: two GPUs (DistributedDataParallel), one GPU, or the CPU.

Boop-1.8 continues from Boop-1.7's released weights. The plan's "init" names the weights to start
from, and its "model" gives the shape. If the plan asks for more layers than the starting weights
have, new layers are inserted where "grow" says, each a copy of its neighbour with its two output
projections (attention and feed-forward) set to zero: a new block then adds nothing to the residual
stream, so the grown model starts out computing exactly what Boop-1.7 computes, and training decides
what the new layers do.

    # Kaggle, GPU T4 x2: one process per GPU
    torchrun --standalone --nproc_per_node=2 training/boop-1.8/train.py --data DATA --run RUN --plan PLAN
    # one GPU, or the CPU
    python training/boop-1.8/train.py --data DATA --run RUN --plan PLAN --device cpu

Data. Training window number i (i = 0, 1, 2, ...) is drawn from a random generator seeded with the
plan's seed and i: the phase that window i falls in picks the source mixture, then a source and a
start offset (the beginning of a conversation or book paragraph). Window i therefore holds training
tokens i*T to (i+1)*T of the run whatever the number of GPUs, and resuming after window n simply
starts at window n. A DistributedSampler (no shuffling, since the windows are already random) hands
the GPUs alternate window numbers, so the two cards never see the same window, and each optimiser
step uses world_size * batch windows. DataLoader workers build the windows and pin them in memory.

Precision. On a GPU of compute capability 8.0 or later, bfloat16 autocast. On older GPUs such as the
T4 (7.5, which has no bfloat16 tensor cores), float16 autocast with a GradScaler. The weights and
AdamW state stay in float32.

Checkpoints. Every --checkpoint-minutes, and when the run stops, the first process writes a rolling
checkpoint (weights, AdamW state, loss scaler, step, tokens, next window, log) to RUN/checkpoints,
keeping the newest --keep. Every file has a SHA-256 sidecar written after it and is read only if it
matches. On start, the trainer resumes from the newest verified checkpoint in RUN/checkpoints or in
--resume-from (for example the previous Kaggle session's output). --snapshot-tokens also saves the
weights alone every so many tokens, for checkpoint selection.
"""

import argparse
import hashlib
import io
import json
import math
import os
import random
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.distributed as dist
from torch.utils.data import DataLoader, Dataset, DistributedSampler

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))
from boop.swiglu import SwiGLUBoop, SwiGLUConfig  # noqa: E402

MODEL = dict(vocab_size=3072, block_size=1024, n_layer=8, n_head=5, n_embd=320, ff_hidden=864,
             pointer_width=64, pointer_strength=16.0)  # Boop-1.7's shape; a plan's "model" overrides it


# ------------------------------------------------------------------ files and checksums
def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def atomic_save(obj, path):
    """torch.save to a temporary name, rename, then write the .sha256 sidecar last."""
    path = Path(path)
    buf = io.BytesIO()
    torch.save(obj, buf)
    data = buf.getvalue()
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_bytes(data)
    os.replace(tmp, path)
    path.with_name(path.name + ".sha256").write_text(f"{sha256_bytes(data)}  {path.name}\n")
    return sha256_bytes(data)


def verified_load(path):
    """Load a file only if its sidecar checksum matches; otherwise return None."""
    path = Path(path)
    side = path.with_name(path.name + ".sha256")
    if not (path.exists() and side.exists()):
        return None
    data = path.read_bytes()
    if sha256_bytes(data) != side.read_text().split()[0]:
        return None
    return torch.load(io.BytesIO(data), map_location="cpu", weights_only=False)


def newest_checkpoint(dirs):
    """The verified checkpoint with the highest step among the given folders, or None."""
    found = []
    for d in dirs:
        if d and Path(d).is_dir():
            found += [(int(p.stem.split("-")[1]), p) for p in Path(d).glob("ckpt-*.pt")]
    for _, p in sorted(found, reverse=True):
        ck = verified_load(p)
        if ck is not None:
            return ck, p
        print(f"skipping {p}: checksum missing or wrong", flush=True)
    return None, None


# ------------------------------------------------------------------ schedule
def load_plan(path):
    plan = json.loads(Path(path).read_text())
    edges = 0
    for ph in plan["phases"]:
        ph["start"] = edges
        edges += ph["tokens"]
        ph["end"] = edges
    plan["total"] = edges
    # The warm-up/stable/decay schedule spans the phases without a learning rate of their own;
    # a phase added later with "lr": [first, last] continues after it without re-warming.
    plan["schedule_total"] = sum(ph["tokens"] for ph in plan["phases"] if "lr" not in ph)
    return plan


def phase_at(plan, tokens):
    for ph in plan["phases"]:
        if tokens < ph["end"]:
            return ph
    return plan["phases"][-1]


def lr_at(plan, tokens):
    """Warm-up, then constant, then a linear decay over the final `decay_fraction` (WSD)."""
    ph = phase_at(plan, tokens)
    if "lr" in ph:
        first, last = ph["lr"]
        return first + (last - first) * min(1.0, (tokens - ph["start"]) / ph["tokens"])
    peak, floor = plan["lr"], plan["lr"] * plan.get("final_lr_ratio", 0.1)
    warm = plan.get("warmup_tokens", 2_000_000)
    total = plan.get("schedule_total", plan["total"])
    decay_start = total * (1 - plan.get("decay_fraction", 0.2))
    if tokens < warm:
        return peak * (tokens + 1) / warm
    if tokens < decay_start:
        return peak
    f = min(1.0, (tokens - decay_start) / max(1, total - decay_start))
    return peak + (floor - peak) * f


# ------------------------------------------------------------------ data
class Source:
    """A token stream (uint16) with document start offsets and optional per-token loss weights.
    The files are memory-mapped, so every DataLoader worker shares the operating system's page cache."""

    def __init__(self, data_dir, name, split):
        d = Path(data_dir)
        self.tokens = np.memmap(d / f"{name}.{split}.bin", dtype=np.uint16, mode="r")
        self.starts = np.fromfile(d / f"{name}.{split}.starts", dtype=np.int64)
        wpath = d / f"{name}.{split}.weights"
        self.weights = np.memmap(wpath, dtype=np.uint8, mode="r") if wpath.exists() else None

    def window(self, rng, T):
        hi = len(self.tokens) - T - 1
        for _ in range(20):
            s = int(self.starts[rng.randrange(len(self.starts))])
            if s <= hi:
                break
        else:
            s = rng.randrange(hi)
        x = np.asarray(self.tokens[s: s + T + 1], dtype=np.int64)
        w = (np.asarray(self.weights[s + 1: s + T + 1], dtype=np.float32) / 255.0) if self.weights is not None \
            else np.ones(T, np.float32)
        return x, w


class Mixture:
    def __init__(self, data_dir, split, names):
        self.sources = {n: Source(data_dir, n, split) for n in names}


class Windows(Dataset):
    """Training windows first, first+1, ...: item k is window first+k, drawn from its own generator."""

    def __init__(self, data_dir, plan, T, first, count):
        self.data_dir, self.plan, self.T, self.first, self.count = data_dir, plan, T, first, count
        self.names = sorted({n for ph in plan["phases"] for n in ph["mix"]})
        self.mix = None  # opened lazily, once per worker process

    def __len__(self):
        return self.count

    def __getitem__(self, k):
        if self.mix is None:
            self.mix = Mixture(self.data_dir, "train", self.names)
        i = self.first + k
        rng = random.Random(self.plan["seed"] * 1_000_000_007 + i)
        ph = phase_at(self.plan, i * self.T)
        names = [n for n in ph["mix"] if ph["mix"][n] > 0]
        n = rng.choices(names, [ph["mix"][n] for n in names])[0]
        x, w = self.mix.sources[n].window(rng, self.T)
        x = torch.from_numpy(x)
        return x[:-1], x[1:], torch.from_numpy(w), i


# ------------------------------------------------------------------ evaluation
@torch.no_grad()
def evaluate(model, val, byte_len, T, n=24, seed=1234, device="cpu", amp=None):
    """Loss and bits per byte on fixed validation windows of each source."""
    model.eval()
    out = {}
    for name, src in val.sources.items():
        rng = random.Random(seed)
        tot_nll, tot_tok, tot_bytes = 0.0, 0, 0
        for _ in range(n):
            x, w = src.window(rng, T)
            xt = torch.from_numpy(x[None, :-1]).to(device)
            yt = torch.from_numpy(x[None, 1:]).to(device)
            with torch.autocast(device.type, dtype=amp, enabled=amp is not None):
                logits, _ = model(xt)
            tot_nll += torch.nn.functional.cross_entropy(logits[0].float(), yt[0], reduction="sum").item()
            tot_tok += T
            tot_bytes += int(byte_len[x[1:]].sum())
        out[name] = {"loss": round(tot_nll / tot_tok, 4), "bpb": round(tot_nll / math.log(2) / tot_bytes, 4)}
    model.train()
    return out


# ------------------------------------------------------------------ model
def make_model(seed):
    torch.manual_seed(seed)
    return SwiGLUBoop(SwiGLUConfig(**MODEL))


def grown_state(sd, n_from, n_to, insert_after):
    """Boop-1.7's state dict with new layers inserted after the given original layers (0-based).
    Each new layer copies the layer before it, with attn.proj and ff.w2 set to zero."""
    assert len(insert_after) == n_to - n_from, "grow.insert_after must list one position per new layer"
    out = {k: v.clone() for k, v in sd.items() if not k.startswith("blocks.")}
    order = []
    for i in range(n_from):
        order.append(("old", i))
        order += [("new", i)] * insert_after.count(i)
    for j, (kind, i) in enumerate(order):
        for k, v in sd.items():
            if k.startswith(f"blocks.{i}."):
                nk = f"blocks.{j}." + k[len(f"blocks.{i}."):]
                t = v.clone()
                if kind == "new" and (nk.endswith("attn.proj.weight") or nk.endswith("ff.w2.weight")):
                    t.zero_()
                out[nk] = t
    return out


def init_weights(model, plan, log):
    """Warm start from the plan's "init" weights, growing the model if the plan asks for more layers."""
    path = HERE.parents[1] / plan["init"]["path"]
    got = hashlib.sha256(path.read_bytes()).hexdigest()
    if got != plan["init"]["sha256"]:
        raise SystemExit(f"init weights checksum mismatch: {got}")
    src = torch.load(path, map_location="cpu", weights_only=False)
    sd = src.get("model", src)
    n_from = src.get("config", {}).get("n_layer", MODEL["n_layer"])
    if MODEL["n_layer"] != n_from:
        sd = grown_state(sd, n_from, MODEL["n_layer"], plan["grow"]["insert_after"])
    missing, unexpected = model.load_state_dict(sd, strict=False)
    missing = [k for k in missing if not k.endswith(("rope_cos", "rope_sin", "mask"))]
    if missing or unexpected:
        raise SystemExit(f"init mismatch: missing {missing}, unexpected {unexpected}")
    log(f"initialised from {plan['init']['path']} ({n_from} layers -> {MODEL['n_layer']})")


def make_opt(model, plan):
    decay, no_decay = [], []
    for _, p in model.named_parameters():
        (decay if p.dim() >= 2 else no_decay).append(p)
    return torch.optim.AdamW([{"params": decay, "weight_decay": plan.get("weight_decay", 0.1)},
                              {"params": no_decay, "weight_decay": 0.0}],
                             lr=plan["lr"], betas=(0.9, 0.95), eps=1e-8)


def state_of(model):
    """Float32 weights on the CPU, whatever device and precision training uses."""
    return {k: v.detach().to("cpu", torch.float32).clone() for k, v in model.state_dict().items()}


# ------------------------------------------------------------------ training
def train(a):
    world = int(os.environ.get("WORLD_SIZE", "1"))
    rank = int(os.environ.get("RANK", "0"))
    local = int(os.environ.get("LOCAL_RANK", "0"))
    cuda = a.device == "cuda"
    if cuda:
        torch.cuda.set_device(local)
        dev = torch.device("cuda", local)
        torch.backends.cuda.matmul.allow_tf32 = True
        torch.backends.cudnn.allow_tf32 = True
    else:
        dev = torch.device("cpu")
        torch.set_num_threads(a.threads)
    if world > 1:
        dist.init_process_group("nccl" if cuda else "gloo")
    main = rank == 0

    def log(msg):
        if main:
            print(msg, flush=True)

    plan = load_plan(a.plan)
    MODEL.update(plan.get("model", {}))
    run = Path(a.run)
    ckdir = run / "checkpoints"
    if main:
        ckdir.mkdir(parents=True, exist_ok=True)
        (run / "snapshots").mkdir(exist_ok=True)
    B, T = a.batch, a.seq
    per_step = world * B  # windows per optimiser step

    if cuda:
        amp = torch.bfloat16 if torch.cuda.get_device_capability(dev)[0] >= 8 else torch.float16
    else:
        amp = torch.bfloat16 if a.bf16 else None
    scaler = torch.amp.GradScaler("cuda", enabled=amp == torch.float16)

    model = make_model(plan["seed"])
    if plan.get("init"):
        init_weights(model, plan, log)
    model.to(dev)
    opt = make_opt(model, plan)
    st = {"step": 0, "tokens": 0, "next_window": 0, "log": [], "sessions": []}
    ck, ck_path = newest_checkpoint([ckdir, a.resume_from])
    if ck:
        model.load_state_dict(ck["model"])
        opt.load_state_dict(ck["opt"])
        if ck.get("scaler") and scaler.is_enabled():
            scaler.load_state_dict(ck["scaler"])
        st = ck["state"]
        if ck["config"] != MODEL:
            raise SystemExit(f"checkpoint shape {ck['config']} differs from the plan's {MODEL}")
        log(f"resumed from {ck_path} at step {st['step']}, {st['tokens']:,} tokens, next window {st['next_window']:,}")
    st["sessions"].append({"start_step": st["step"], "start_tokens": st["tokens"], "world": world, "batch": B, "seq": T,
                           "device": torch.cuda.get_device_name(dev) if cuda else "cpu", "amp": str(amp),
                           "host": a.host_label, "time": time.time()})
    n_params = sum(p.numel() for p in model.parameters())
    log(f"{n_params:,} parameters; {world} process(es) x batch {B} x {T} tokens = {per_step * T:,} tokens per step; "
        f"autocast {amp}; loss scaling {'on' if scaler.is_enabled() else 'off'}")

    net = model
    if a.compile:
        net = torch.compile(net)
    if world > 1:
        net = torch.nn.parallel.DistributedDataParallel(net, device_ids=[local] if cuda else None)

    names = sorted({n for ph in plan["phases"] for n in ph["mix"]})
    val_data = Mixture(a.data, "val", names) if main else None
    tok_bytes = np.array(json.loads((Path(a.data) / "token_bytes.json").read_text()), dtype=np.int64)
    meta = json.loads((Path(a.data) / "meta.json").read_text())

    remaining = max(0, math.ceil((plan["total"] - st["tokens"]) / T))
    remaining -= remaining % per_step
    data = Windows(a.data, plan, T, st["next_window"], remaining)
    sampler = DistributedSampler(data, num_replicas=world, rank=rank, shuffle=False, drop_last=True)
    loader = DataLoader(data, batch_size=B, sampler=sampler, num_workers=a.workers, pin_memory=cuda,
                        drop_last=True, persistent_workers=a.workers > 0,
                        prefetch_factor=4 if a.workers > 0 else None)

    def save_checkpoint():
        if not main:
            return
        p = ckdir / f"ckpt-{st['step']:08d}.pt"
        atomic_save({"model": state_of(model), "opt": opt.state_dict(), "scaler": scaler.state_dict(), "state": st,
                     "config": MODEL, "plan": plan, "data_meta": meta, "tokeniser_sha256": meta.get("tokeniser_sha256")}, p)
        old = sorted(ckdir.glob("ckpt-*.pt"))[:-a.keep]
        for q in old:
            q.unlink(missing_ok=True)
            q.with_name(q.name + ".sha256").unlink(missing_ok=True)
        print(f"checkpoint {p.name} (keeping {min(a.keep, len(old) + a.keep)})", flush=True)

    def agree(*flags):
        """Every process takes the first process's decisions, so they stop and save together."""
        t = torch.tensor([float(f) for f in flags], device=dev)
        if world > 1:
            dist.broadcast(t, 0)
        return [bool(v) for v in t.tolist()]

    t0 = time.time()
    last_ck = last_eval = time.time()
    t_log, tok_log = time.time(), st["tokens"]
    sync_every = 10
    stop_reason = "plan complete"
    if cuda:
        torch.cuda.reset_peak_memory_stats(dev)
    net.train()
    for x, y, w, idx in loader:
        if a.check_windows and st["step"] < a.check_windows:
            got = idx.to(dev)
            if world > 1:
                parts = [torch.empty_like(got) for _ in range(world)]
                dist.all_gather(parts, got)
                got = torch.cat(parts)
            got = sorted(got.tolist())
            want = list(range(st["next_window"], st["next_window"] + per_step))
            if got != want:
                raise SystemExit(f"window check failed at step {st['step']}: {got[:6]}... != {want[:6]}...")
            if st["step"] + 1 == a.check_windows:
                log(f"window check passed: steps up to {st['step']} used windows exactly once across {world} process(es)")
        lr = lr_at(plan, st["tokens"])
        for g in opt.param_groups:
            g["lr"] = lr
        x, y, w = x.to(dev, non_blocking=True), y.to(dev, non_blocking=True), w.to(dev, non_blocking=True)
        with torch.autocast(dev.type, dtype=amp, enabled=amp is not None):
            _, loss = net(x, y, loss_mask=w)
        scaler.scale(loss).backward()
        scaler.unscale_(opt)
        gn = torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        scaler.step(opt)
        scaler.update()
        opt.zero_grad(set_to_none=True)
        st["step"] += 1
        st["tokens"] += per_step * T
        st["next_window"] += per_step
        if main and a.snapshot_tokens and st["tokens"] // a.snapshot_tokens != (st["tokens"] - per_step * T) // a.snapshot_tokens:
            snap = run / "snapshots" / f"snapshot-{st['tokens']:011d}.pt"
            atomic_save({"model": state_of(model), "config": MODEL, "tokens": st["tokens"], "step": st["step"],
                         "phase": phase_at(plan, st["tokens"] - 1)["name"]}, snap)
            print(f"snapshot {snap.name}", flush=True)
        if st["step"] % a.log_every == 0:
            lv = loss.detach().float()
            if world > 1:
                dist.all_reduce(lv)
                lv /= world
            now = time.time()
            rec = {"step": st["step"], "loss": round(lv.item(), 4), "lr": lr, "gnorm": round(gn.item(), 3),
                   "phase": phase_at(plan, st["tokens"] - 1)["name"], "tokens": st["tokens"],
                   "tok_s": round((st["tokens"] - tok_log) / (now - t_log)), "time": round(now, 1)}
            if cuda:
                mem = torch.tensor([torch.cuda.max_memory_allocated(dev) / 2**30, torch.cuda.max_memory_reserved(dev) / 2**30], device=dev)
                if world > 1:
                    parts = [torch.empty_like(mem) for _ in range(world)]
                    dist.all_gather(parts, mem)
                else:
                    parts = [mem]
                rec["peak_gb"] = [[round(v, 2) for v in p.tolist()] for p in parts]  # per GPU: [allocated, reserved]
                rec["scale"] = scaler.get_scale() if scaler.is_enabled() else None
            t_log, tok_log = now, st["tokens"]
            st["log"].append(rec)
            log(json.dumps(rec))
        if st["step"] % sync_every == 0 or st["tokens"] >= plan["total"]:
            now = time.time()
            stop = (st["tokens"] >= plan["total"] or (a.max_hours and now - t0 > a.max_hours * 3600)
                    or (a.stop_step and st["step"] >= a.stop_step) or (run / "STOP").exists())
            stop, save, ev = agree(stop, now - last_ck > a.checkpoint_minutes * 60, now - last_eval > a.eval_minutes * 60)
            if ev:
                if main:
                    res = evaluate(model, val_data, tok_bytes, T, n=a.eval_windows, device=dev, amp=amp)
                    st["log"].append({"step": st["step"], "tokens": st["tokens"], "eval": res, "time": round(time.time(), 1)})
                    print(json.dumps({"eval": res, "step": st["step"]}), flush=True)
                if world > 1:
                    dist.barrier()
                last_eval = time.time()
            if stop:
                stop_reason = ("plan complete" if st["tokens"] >= plan["total"] else
                               "stop step" if a.stop_step and st["step"] >= a.stop_step else "time limit or STOP file")
                break
            if save:
                save_checkpoint()
                last_ck = time.time()
    st["sessions"][-1].update({"end_step": st["step"], "end_tokens": st["tokens"], "seconds": round(time.time() - t0, 1),
                               "stop": stop_reason})
    save_checkpoint()
    if main and st["tokens"] >= plan["total"]:
        atomic_save({"model": state_of(model), "config": MODEL, "tokens": st["tokens"], "step": st["step"]}, run / "final.pt")
    log("finished " + json.dumps({"step": st["step"], "tokens": st["tokens"], "stop": stop_reason,
                                  "session_seconds": st["sessions"][-1]["seconds"]}))
    if world > 1:
        dist.barrier()
        dist.destroy_process_group()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--run", required=True)
    ap.add_argument("--plan", default=str(HERE / "plan.json"))
    ap.add_argument("--device", default="cuda", help="cuda or cpu")
    ap.add_argument("--batch", type=int, default=32, help="windows per process per step")
    ap.add_argument("--seq", type=int, default=1024)
    ap.add_argument("--workers", type=int, default=2, help="DataLoader workers per process")
    ap.add_argument("--threads", type=int, default=4, help="CPU threads (CPU training only)")
    ap.add_argument("--bf16", action="store_true", help="bfloat16 autocast on the CPU")
    ap.add_argument("--compile", action="store_true", help="torch.compile the model")
    ap.add_argument("--resume-from", default=None, help="another folder of checkpoints, e.g. the previous session's")
    ap.add_argument("--checkpoint-minutes", type=float, default=25)
    ap.add_argument("--keep", type=int, default=3, help="rolling checkpoints to keep")
    ap.add_argument("--snapshot-tokens", type=int, default=0, help="also save the weights every this many tokens")
    ap.add_argument("--eval-minutes", type=float, default=20)
    ap.add_argument("--eval-windows", type=int, default=24)
    ap.add_argument("--log-every", type=int, default=20)
    ap.add_argument("--max-hours", type=float, default=0)
    ap.add_argument("--stop-step", type=int, default=0, help="stop (and checkpoint) at this step; for resume tests")
    ap.add_argument("--check-windows", type=int, default=0, help="for this many steps, check that every window is used once")
    ap.add_argument("--host-label", default="", help="recorded in the checkpoint's session log, e.g. kaggle-t4x2")
    train(ap.parse_args())
