"""Train Boop-1.8 on one machine or on two at once (local SGD with token-weighted averaging).

Boop-1.8 continues from Boop-1.7's released weights. The plan's "init" names the weights to start
from, and its "model" gives the shape. If the plan asks for more layers than the starting weights
have, new layers are inserted where "grow" says, each a copy of its neighbour with its two output
projections (attention and feed-forward) set to zero: a new block then adds nothing to the residual
stream, so the grown model starts out computing exactly what Boop-1.7 computes, and training decides
what the new layers do. This file is otherwise Boop-1.7's trainer (training/boop-1.7/train.py).

Two roles share one model:

* the coordinator (Claude Code's machine) trains, and every `--round-minutes` merges its own
  progress with the newest progress file from the worker into a new numbered *global* version;
* the worker (Camber) trains from the newest global version and, every `--round-minutes`,
  writes its weights and the number of tokens it trained on since that version.

The merge is a token-weighted average of each side's change from the global version it started
from (local SGD / model averaging, as in DiLoCo with an outer learning rate of 1 and no outer
momentum). A worker file built on the previous global version is still used: its change is taken
relative to that version. Files move through a shared folder (Camber Stash); every file has a
SHA-256 sidecar written after it, and nothing is read until its checksum matches.

Each side keeps its own resumable checkpoint (weights, AdamW state, step, tokens, RNG states,
sampler state, phase and metrics), and the coordinator's checkpoint also holds every global
version's metadata, so the run can be resumed on either machine or continued on one alone.

    python training/boop-1.8/train.py --role coordinator --data DATA --run runs/boop-1.8 --exchange X --bf16 --seq 1024
    python training/boop-1.8/train.py --role worker      --data DATA --run /home/jovyan/... --exchange X --seq 1024
    python training/boop-1.8/train.py --role solo        --data DATA --run runs/boop-1.8-solo --seq 1024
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

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))
from boop.swiglu import SwiGLUBoop, SwiGLUConfig  # noqa: E402

MODEL = dict(vocab_size=3072, block_size=1024, n_layer=8, n_head=5, n_embd=320, ff_hidden=864,
             pointer_width=64, pointer_strength=16.0)  # Boop-1.7's shape; a plan's "model" overrides it


# ------------------------------------------------------------------ files and checksums
def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def atomic_save(obj, path):
    """torch.save to a temporary name, rename, then write the .sha256 sidecar last."""
    path = Path(path)
    buf = io.BytesIO()
    torch.save(obj, buf)
    data = buf.getvalue()
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_bytes(data)
    os.replace(tmp, path)
    side = path.with_name(path.name + ".sha256")
    side.write_text(f"{sha256_bytes(data)}  {path.name}\n")
    return sha256_bytes(data)


def verified_load(path):
    """Load a file only if its sidecar checksum matches; otherwise return None."""
    path = Path(path)
    side = path.with_name(path.name + ".sha256")
    if not (path.exists() and side.exists()):
        return None
    want = side.read_text().split()[0]
    data = path.read_bytes()
    if sha256_bytes(data) != want:
        return None
    return torch.load(io.BytesIO(data), map_location="cpu", weights_only=False)


# ------------------------------------------------------------------ data
class Source:
    """A token stream (uint16) with document start offsets and optional per-token loss weights."""

    def __init__(self, data_dir, name, split):
        d = Path(data_dir)
        self.tokens = np.fromfile(d / f"{name}.{split}.bin", dtype=np.uint16)
        self.starts = np.fromfile(d / f"{name}.{split}.starts", dtype=np.int64)
        wpath = d / f"{name}.{split}.weights"
        self.weights = np.fromfile(wpath, dtype=np.uint8) if wpath.exists() else None

    def window(self, rng, T):
        hi = len(self.tokens) - T - 1
        for _ in range(20):
            s = int(self.starts[rng.randrange(len(self.starts))])
            if s <= hi:
                break
        else:
            s = rng.randrange(hi)
        x = self.tokens[s: s + T + 1].astype(np.int64)
        w = (self.weights[s + 1: s + T + 1].astype(np.float32) / 255.0) if self.weights is not None else np.ones(T, np.float32)
        return x, w


class Mixture:
    def __init__(self, data_dir, split, names):
        self.sources = {n: Source(data_dir, n, split) for n in names}

    def batch(self, rng, weights, B, T):
        names = [n for n in weights if weights[n] > 0]
        probs = [weights[n] for n in names]
        xs, ws = [], []
        for _ in range(B):
            n = rng.choices(names, probs)[0]
            x, w = self.sources[n].window(rng, T)
            xs.append(x)
            ws.append(w)
        x = torch.from_numpy(np.stack(xs))
        return x[:, :-1].contiguous(), x[:, 1:].contiguous(), torch.from_numpy(np.stack(ws))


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


# ------------------------------------------------------------------ evaluation
@torch.no_grad()
def evaluate(model, val, byte_len, T, n=24, seed=1234):
    """Loss and bits per byte on fixed validation windows of each source."""
    model.eval()
    out = {}
    for name, src in val.sources.items():
        rng = random.Random(seed)
        tot_nll, tot_tok, tot_bytes = 0.0, 0, 0
        for _ in range(n):
            x, w = src.window(rng, T)
            xt = torch.from_numpy(x[None, :-1])
            yt = torch.from_numpy(x[None, 1:])
            logits, _ = model(xt)
            nll = torch.nn.functional.cross_entropy(logits[0], yt[0], reduction="sum").item()
            tot_nll += nll
            tot_tok += T
            tot_bytes += int(byte_len[x[1:]].sum())
        out[name] = {"loss": round(tot_nll / tot_tok, 4), "bpb": round(tot_nll / math.log(2) / tot_bytes, 4)}
    model.train()
    return out


# ------------------------------------------------------------------ training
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


def init_weights(model, plan):
    """Warm start from the plan's "init" weights, growing the model if the plan asks for more layers."""
    src = torch.load(HERE.parents[1] / plan["init"]["path"], map_location="cpu", weights_only=False)
    got = hashlib.sha256((HERE.parents[1] / plan["init"]["path"]).read_bytes()).hexdigest()
    if got != plan["init"]["sha256"]:
        raise SystemExit(f"init weights checksum mismatch: {got}")
    sd = src.get("model", src)
    n_from = src.get("config", {}).get("n_layer", MODEL["n_layer"])
    if MODEL["n_layer"] != n_from:
        sd = grown_state(sd, n_from, MODEL["n_layer"], plan["grow"]["insert_after"])
    missing, unexpected = model.load_state_dict(sd, strict=False)
    missing = [k for k in missing if not k.endswith(("rope_cos", "rope_sin", "mask"))]
    if missing or unexpected:
        raise SystemExit(f"init mismatch: missing {missing}, unexpected {unexpected}")
    print(f"initialised from {plan['init']['path']} ({n_from} layers -> {MODEL['n_layer']})", flush=True)


def make_opt(model, plan):
    decay, no_decay = [], []
    for n, p in model.named_parameters():
        (decay if p.dim() >= 2 else no_decay).append(p)
    return torch.optim.AdamW([{"params": decay, "weight_decay": plan.get("weight_decay", 0.1)},
                              {"params": no_decay, "weight_decay": 0.0}],
                             lr=plan["lr"], betas=(0.9, 0.95), eps=1e-8)


def state_of(model):
    return {k: v.detach().clone() for k, v in model.state_dict().items()}


def rng_state(py_rng):
    return {"python": py_rng.getstate(), "torch": torch.get_rng_state()}


def train(a):
    plan = load_plan(a.plan)
    MODEL.update(plan.get("model", {}))
    run = Path(a.run)
    run.mkdir(parents=True, exist_ok=True)
    ex = Path(a.exchange) if a.exchange else None
    if ex:
        ex.mkdir(parents=True, exist_ok=True)
    torch.set_num_threads(a.threads)
    names = sorted({n for ph in plan["phases"] for n in ph["mix"]})
    train_data = Mixture(a.data, "train", names)
    val_data = Mixture(a.data, "val", names)
    tok_bytes = np.array(json.loads((Path(a.data) / "token_bytes.json").read_text()), dtype=np.int64)
    meta = json.loads((Path(a.data) / "meta.json").read_text())

    model = make_model(plan["seed"])
    if plan.get("init"):
        init_weights(model, plan)
    opt = make_opt(model, plan)
    py_rng = random.Random(f"{plan['seed']}-{a.role}")
    ck_path = run / "checkpoint.pt"
    st = {"step": 0, "local_tokens": 0, "version": 0, "base_tokens": 0, "since_base": 0, "seq": 0,
          "log": [], "merges": [], "globals": {}}
    ck = verified_load(ck_path)
    if ck:
        model.load_state_dict(ck["model"])
        opt.load_state_dict(ck["opt"])
        py_rng.setstate(ck["rng"]["python"])
        torch.set_rng_state(ck["rng"]["torch"])
        st = ck["state"]
        print(f"resumed {a.role} at step {st['step']}, global v{st['version']}", flush=True)
    base = {k: v.clone() for k, v in (ck["base"] if ck else state_of(model)).items()}
    prev_bases = ck.get("prev_bases", {}) if ck else {}
    worker_prev = ck.get("worker_prev", {}) if ck else {}
    if ck and "last_worker" not in st:
        # Checkpoints from before incremental merging: the resume-test file was the last merged one.
        lw = [m for m in st["merges"] if "file" in m]
        if lw:
            f = ex / lw[-1]["file"] if ex else None
            w = verified_load(f) if f else None
            if w is not None:
                st["last_worker"] = {"base": w["base_version"], "file": f.name, "tokens": w["tokens_since_base"]}
                worker_prev.update({k: t.clone() for k, t in w["model"].items()})

    if a.role == "coordinator" and st["version"] == 0 and ex and not (ex / "global-v0.pt").exists():
        atomic_save({"model": base, "version": 0, "tokens": 0, "config": MODEL}, ex / "global-v0.pt")
        st["globals"]["0"] = {"tokens": 0, "time": time.time()}

    def save_checkpoint():
        atomic_save({"model": state_of(model), "opt": opt.state_dict(), "rng": rng_state(py_rng), "state": st,
                     "base": base, "prev_bases": prev_bases, "worker_prev": worker_prev, "config": MODEL, "plan": plan, "data_meta": meta,
                     "role": a.role, "tokeniser_sha256": meta.get("tokeniser_sha256")}, ck_path)

    def adopt_global(v, g):
        nonlocal base
        prev_bases[str(st["version"])] = base
        for k in list(prev_bases):
            if int(k) < v - 2:
                del prev_bases[k]
        base = {k: t.clone() for k, t in g["model"].items()}
        model.load_state_dict(base)
        st["version"], st["base_tokens"], st["since_base"] = v, g["tokens"], 0

    def newest_global():
        vs = sorted((int(p.stem.split("-v")[1]) for p in ex.glob("global-v*.pt")), reverse=True)
        for v in vs:
            if v <= st["version"]:
                return None
            g = verified_load(ex / f"global-v{v}.pt")
            if g is not None:
                return v, g
        return None

    if a.role == "worker" and ex and not ck:
        for _ in range(60):  # start from the coordinator's version, not just the same seed
            got = newest_global() if st["version"] >= 0 else None
            g0 = verified_load(ex / "global-v0.pt")
            if got or g0 is not None:
                break
            time.sleep(10)
        if got:
            adopt_global(*got)
        elif g0 is not None:
            base = {k: t.clone() for k, t in g0["model"].items()}
            model.load_state_dict(base)
        print(f"worker starting from global v{st['version']}", flush=True)

    def merge():
        """Coordinator: combine local progress and the newest usable worker file."""
        mine = {k: v - base[k] for k, v in state_of(model).items()}
        parts = [(mine, st["since_base"], "local", st["version"])]
        # A worker file's change is measured from its base version. A later file from the same base
        # also contains the progress of the earlier one, so only its increment over the last merged
        # file (weights and tokens) is added.
        last = st.get("last_worker")
        newest = {}
        for p in sorted(ex.glob("worker-v*-s*.pt")):
            v = int(p.name.split("-v")[1].split("-")[0])
            if last and (v < last["base"] or p.name <= last["file"]):
                continue
            if str(v) == str(st["version"]) or str(v) in prev_bases:
                newest[v] = p  # sorted by name: the newest sequence number for each base wins
        for v in sorted(newest):
            w = verified_load(newest[v])
            if w is None:
                break  # merge in order; a file still arriving waits for the next round
            if last and v == last["base"]:
                ref, done = worker_prev, last["tokens"]
            else:
                ref, done = (base if v == st["version"] else prev_bases[str(v)]), 0
            if w["tokens_since_base"] > done:
                parts.append(({k: w["model"][k] - ref[k] for k in ref}, w["tokens_since_base"] - done, newest[v].name, v))
            last = st["last_worker"] = {"base": v, "file": newest[v].name, "tokens": w["tokens_since_base"]}
            worker_prev.clear()
            worker_prev.update({k: t.clone() for k, t in w["model"].items()})
        total = sum(p[1] for p in parts)
        if total == 0:
            return False
        new = {k: base[k] + sum(p[0][k] * (p[1] / total) for p in parts) for k in base}
        v = st["version"] + 1
        gtok = st["base_tokens"] + total
        atomic_save({"model": new, "version": v, "tokens": gtok, "config": MODEL}, ex / f"global-v{v}.pt")
        for p in parts[1:]:
            st["merges"].append({"file": p[2], "base_version": p[3], "tokens": p[1]})
        st["merges"].append({"version": v, "global_tokens": gtok, "local_tokens": parts[0][1],
                             "worker_tokens": sum(p[1] for p in parts[1:]), "time": time.time()})
        st["globals"][str(v)] = {"tokens": gtok, "time": time.time()}
        adopt_global(v, {"model": new, "tokens": gtok})
        print(f"merged global v{v}: {gtok:,} tokens; local {parts[0][1]:,}, worker "
              f"{sum(p[1] for p in parts[1:]):,} ({', '.join(p[2] for p in parts[1:]) or 'none'})", flush=True)
        return True

    B, T = a.batch, a.seq
    round_start = time.time()
    last_eval = time.time()
    t0 = time.time()
    model.train()
    while True:
        gtok = st["base_tokens"] + st["since_base"] * a.progress_scale
        if gtok >= plan["total"] or (a.max_hours and time.time() - t0 > a.max_hours * 3600) or (run / "STOP").exists():
            break
        ph = phase_at(plan, gtok)
        lr = lr_at(plan, gtok)
        for g in opt.param_groups:
            g["lr"] = lr
        x, y, w = train_data.batch(py_rng, ph["mix"], B, T)
        with torch.autocast("cpu", dtype=torch.bfloat16, enabled=a.bf16):
            _, loss = model(x, y, loss_mask=w)
        loss.backward()
        gn = torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0).item()
        opt.step()
        opt.zero_grad(set_to_none=True)
        st["step"] += 1
        st["local_tokens"] += B * T
        st["since_base"] += B * T
        if st["step"] % 20 == 0:
            rec = {"step": st["step"], "loss": round(loss.item(), 4), "lr": lr, "gnorm": round(gn, 3), "phase": ph["name"],
                   "global_tokens_est": int(gtok), "version": st["version"], "time": round(time.time(), 1)}
            st["log"].append(rec)
            print(json.dumps(rec), flush=True)
        if time.time() - last_eval > a.eval_minutes * 60:
            ev = evaluate(model, val_data, tok_bytes, T, n=a.eval_windows)
            st["log"].append({"step": st["step"], "eval": ev, "version": st["version"], "time": round(time.time(), 1)})
            print(json.dumps({"eval": ev, "step": st["step"]}), flush=True)
            last_eval = time.time()
        if ex and time.time() - round_start > a.round_minutes * 60:
            if a.role == "worker":
                st["seq"] += 1
                atomic_save({"model": state_of(model), "base_version": st["version"], "tokens_since_base": st["since_base"],
                             "step": st["step"], "time": time.time()},
                            ex / f"worker-v{st['version']:04d}-s{st['seq']:04d}.pt")
                got = newest_global()
                if got:
                    adopt_global(*got)
                    print(f"worker adopted global v{st['version']}", flush=True)
            else:
                merge()
            save_checkpoint()
            round_start = time.time()
            plan = load_plan(a.plan)  # phases (and their data sources) may be added while training runs
            new_names = sorted({n for ph in plan["phases"] for n in ph["mix"]})
            if new_names != names:
                names = new_names
                train_data, val_data = Mixture(a.data, "train", names), Mixture(a.data, "val", names)
                meta = json.loads((Path(a.data) / "meta.json").read_text())
                print(f"data sources now {names}", flush=True)
        elif not ex and time.time() - round_start > a.round_minutes * 60:
            save_checkpoint()
            round_start = time.time()
    if a.role == "worker" and ex and st["since_base"] > 0:
        st["seq"] += 1
        atomic_save({"model": state_of(model), "base_version": st["version"], "tokens_since_base": st["since_base"],
                     "step": st["step"], "time": time.time()}, ex / f"worker-v{st['version']:04d}-s{st['seq']:04d}.pt")
    save_checkpoint()
    print("finished", json.dumps({"step": st["step"], "version": st["version"]}), flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--role", choices=["coordinator", "worker", "solo"], required=True)
    ap.add_argument("--data", required=True)
    ap.add_argument("--run", required=True)
    ap.add_argument("--plan", default=str(HERE / "plan.json"))
    ap.add_argument("--exchange", default=None)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--seq", type=int, default=1024)
    ap.add_argument("--eval-windows", type=int, default=24)
    ap.add_argument("--bf16", action="store_true")
    ap.add_argument("--round-minutes", type=float, default=30)
    ap.add_argument("--eval-minutes", type=float, default=20)
    ap.add_argument("--max-hours", type=float, default=0)
    ap.add_argument("--progress-scale", type=float, default=1.0,
                    help="how many global tokens one local token counts for in the schedule (e.g. 1.3 on the coordinator)")
    train(ap.parse_args())
