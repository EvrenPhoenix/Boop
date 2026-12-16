"""Boop-1.5 CPU trainer. The checkpoint step counts completed updates."""

import argparse, math, time, random, hashlib, json, resource
from pathlib import Path
from collections import defaultdict
import torch
from boop.rotary import RotaryBoop, RotaryConfig
from boop.tokeniser import CharTokeniser
from boop.paths import guard_not_in_models, repo_root

DATA = repo_root() / "datasets/boop-1.5/v4"
SEED = 1515


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def encode(dialogue, tok):
    ids, labels = [], []
    for line in dialogue.splitlines():
        row = tok.encode(line + "\n")
        skip = len(tok.encode("Boop:")) if line.startswith("Boop:") else len(row)
        ids.extend(row)
        labels.extend([-100] * skip + row[skip:])
    assert len(ids) <= 513
    return torch.tensor([ids[:-1], labels[1:]])


def batches(split, tok):
    rows = defaultdict(list)
    for d in (DATA / f"{split}.txt").read_text().strip().split("\n\n"):
        row = encode(d, tok)
        n = row.size(1)
        length = 8 * math.ceil(n / 8) if n <= 128 else (192 if n <= 192 else 512)
        batch = torch.zeros((2, length), dtype=torch.long)
        batch[1].fill_(-100)
        batch[:, :n] = row
        rows[length].append(batch)
    return [torch.stack(group) for group in rows.values()]


@torch.no_grad()
def validate(model, val):
    model.eval()
    total = n = 0
    for batch in val:
        x, y = batch.unbind(1)
        count = (y != -100).sum().item()
        total += model(x, y)[1].item() * count
        n += count
    model.train()
    return total / n


def save(path, state):
    tmp = path.with_suffix(".tmp")
    torch.save(state, tmp)
    loaded = torch.load(tmp, weights_only=True)
    assert loaded["step"] == state["step"] and all(
        torch.equal(t, loaded["model"][k]) for k, t in state["model"].items()
    )
    checksum = digest(tmp)
    tmp.replace(path)
    path.with_suffix(".sha256").write_text(checksum + "  " + path.name + "\n")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="runs/boop-1.5")
    p.add_argument("--resume", type=Path)
    p.add_argument("--steps", type=int, default=4800)
    p.add_argument("--stop-after", type=int)
    p.add_argument(
        "--refine-from", type=Path, help="Start a new refinement schedule at a base checkpoint"
    )
    args = p.parse_args()
    if args.resume and args.refine_from:
        p.error("Choose resume or refinement")
    out = guard_not_in_models(args.out)
    out.mkdir(exist_ok=True, parents=True)
    if not args.resume and (out / "latest.pt").exists():
        p.error("Choose another directory or use --resume")
    random.seed(SEED)
    torch.manual_seed(SEED)
    torch.set_num_threads(2)
    tok = CharTokeniser.load(DATA / "tokenizer.json")
    files = {f: digest(DATA / f) for f in ["train.txt", "val.txt", "tokenizer.json"]}
    data = batches("train", tok)
    origin = args.resume or args.refine_from
    ck = torch.load(origin, weights_only=True) if origin else None
    refining = bool(args.refine_from or (ck and ck.get("refining")))
    if refining:
        data.extend(batches("refine", tok))
        if args.refine_from and ck.get("refining"):
            p.error("Use a base checkpoint with --refine-from")
    val = batches("val", tok)
    sizes = [max(1, 768 // b.size(2)) for b in data]
    weights = [len(b) / s for b, s in zip(data, sizes)]
    cfg = RotaryConfig()
    m = RotaryBoop(cfg)
    opt = torch.optim.AdamW(
        [
            dict(
                params=[p for p in m.parameters() if p.dim() == dim],
                weight_decay=0.05 if dim == 2 else 0,
            )
            for dim in [1, 2]
        ],
        betas=(0.9, 0.98),
        fused=True,
    )
    print(m.num_params(), files, flush=True)
    step = seen = scored = positions = elapsed = bad = 0
    best = float("inf")
    history = []
    phase_start = 0
    if refining and not args.refine_from:
        files["refine.txt"] = digest(DATA / "refine.txt")
    if ck:
        assert ck["data"] == files and ck["config"] == cfg.to_dict()
        m.load_state_dict(ck["model"])
        opt.load_state_dict(ck["optimizer"])
        random.setstate(ck["python_rng"])
        torch.set_rng_state(ck["torch_rng"])
        step, seen, scored, positions, elapsed, best, bad, history = [
            ck[k] for k in ("step", "seen", "scored", "positions", "elapsed", "best", "bad", "history")
        ]
        if args.refine_from:
            files["refine.txt"] = digest(DATA / "refine.txt")
            phase_start = step
            bad = 0
        else:
            phase_start = ck.get("phase_start", 0)
        if not args.refine_from and args.steps != ck["steps"] and step < ck["steps"]:
            p.error("Resume with the original schedule")
        if step >= args.steps:
            p.error("Increase --steps to continue")
    start = time.monotonic()

    def log(loss, lr, grad):
        nonlocal best, bad
        v = validate(m, val)
        row = dict(
            step=step,
            train=loss,
            val=v,
            lr=lr,
            grad=grad,
            tokens=seen,
            targets=scored,
            positions=positions,
            seconds=elapsed + time.monotonic() - start,
            peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        )
        history.append(row)
        print(json.dumps(row), flush=True)
        (out / "log.json").write_text(json.dumps(history, indent=1) + "\n")
        bad = 0 if v < best else bad + 1
        best = min(v, best)
        state = dict(
            model=m.state_dict(),
            config=cfg.to_dict(),
            optimizer=opt.state_dict(),
            python_rng=random.getstate(),
            torch_rng=torch.get_rng_state(),
            data=files,
            steps=args.steps,
            step=step,
            elapsed=row["seconds"],
            seen=seen,
            positions=positions,
            scored=scored,
            best=best,
            bad=bad,
            history=history,
            seed=SEED,
            refining=refining,
            phase_start=phase_start,
        )
        save(out / "latest.pt", state)
        if not bad:
            save(out / "best.pt", state)

    if args.refine_from:
        save(out / "best.pt", ck)
    if step == 0:
        log(None, 0, None)
    losses = []
    while step < args.steps:
        lr = (
            0.0013 * min((step + 1) / 160, 1)
            if step < 160
            else 0.00007 + 0.000615 * (1 + math.cos(math.pi * (step - 160) / (args.steps - 160)))
        )
        if refining:
            progress = (step - phase_start) / (args.steps - phase_start)
            lr = 0.00004 + 0.00023 * (1 + math.cos(math.pi * progress))
        for group in opt.param_groups:
            group["lr"] = lr
        i = random.choices(range(len(data)), weights)[0]
        x, y = data[i][torch.randint(len(data[i]), (sizes[i],))].unbind(1)
        # Newlines delimit turns and also pad the right edge.
        seen += int((x != 0).sum() + (x[:, 1:] != 0).logical_and(x[:, :-1] == 0).sum())
        positions += x.numel()
        scored += int((y != -100).sum())
        opt.zero_grad(set_to_none=True)
        loss = m(x, y)[1]
        loss.backward()
        grad = torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0, error_if_nonfinite=True)
        opt.step()
        losses.append(loss.item())
        step += 1
        if step % 100 == 0 or step == args.steps or step == args.stop_after:
            log(sum(losses) / len(losses), lr, grad.item())
            losses = []
            if step == args.stop_after or bad >= (10 if refining else 7):
                break


if __name__ == "__main__":
    main()
