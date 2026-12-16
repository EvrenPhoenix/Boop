"""Prefer low validation loss across task families, avoiding dominance by repeated slot patterns."""
import argparse
import json
from pathlib import Path
import torch
from boop.inference import load_boop
from boop.paths import repo_root

DATA = repo_root() / "datasets/boop-1.5/v4"


@torch.no_grad()
def assess(path):
    model, tok = load_boop(weights=path, tokeniser=DATA / "tokenizer.json", threads=1)
    rows = (DATA / "val.txt").read_text().strip().split("\n\n")
    losses = {}
    for key, subset in [("conversation", rows[:20]), ("slots", rows[20:80]), ("maths", rows[80:])]:
        total = count = 0
        for dialogue in subset:
            ids, targets = [], []
            for line in dialogue.splitlines():
                row = tok.encode(line + "\n")
                prefix = len(tok.encode("Boop:")) if line.startswith("Boop:") else len(row)
                ids.extend(row)
                targets.extend([-100] * prefix + row[prefix:])
            n = sum(t != -100 for t in targets)
            total += n * model(torch.tensor([ids[:-1]]), torch.tensor([targets[1:]]))[1].item()
            count += n
        losses[key] = total / count
    losses["weighted"] = .6 * losses["conversation"] + .3 * losses["slots"] + .1 * losses["maths"]
    return losses


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("files", type=Path, nargs="+")
    paths = p.parse_args().files
    print(json.dumps({str(path): assess(path) for path in paths}, indent=2))
