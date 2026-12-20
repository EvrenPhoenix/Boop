"""Portable Boop weights: model parameters only, float32, on the CPU, with provenance.

    python -m training.common.weights export CHECKPOINT.pt OUT.pt   # checkpoint -> portable weights
    python -m training.common.weights verify OUT.pt                 # checksum and structure
    python -m training.common.weights soup OUT.pt A.pt B.pt --name N  # uniform average of same-model weights

Two kinds of file exist and must not be confused:

* a training checkpoint (checkpoint.py) resumes training exactly: weights, optimiser moments, step
  count, data cursor, counters, RNG and back-end extras;
* a portable weights file (this module) holds the weights and where they came from. It starts a new
  run (fine-tuning, a new phase, another back-end) with a fresh optimiser, feeds evaluation and the
  browser export (src/boop/export2.py). It cannot resume a run with identical results.

Both are back-end neutral: the GPU and TPU trainers build the same PyTorch module (boop.model2), so
parameter names and shapes map one to one and no conversion step is needed.
"""

import argparse
import json
import sys
import time
from pathlib import Path

FORMAT = "boop-weights/1"


def from_checkpoint(st):
    return st["model"] if isinstance(st.get("model"), dict) else st


def save(state_dict, path, *, name, recipe_sha256, tokenizer_sha256, model_cfg, source=None, counters=None):
    import torch
    from training.common.checkpoint import sha256_file
    path = Path(path)
    if path.exists():
        raise FileExistsError(f"{path} exists; portable weights are never overwritten")
    sd = {k: v.detach().to("cpu", torch.float32).contiguous() for k, v in state_dict.items()}
    meta = {"format": FORMAT, "name": name, "recipe_sha256": recipe_sha256, "tokenizer_sha256": tokenizer_sha256,
            "model": model_cfg, "source": source or {}, "counters": counters or {},
            "parameters": sum(v.numel() for k, v in sd.items()),
            "written_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    tmp = path.with_name("." + path.name + ".tmp")
    torch.save({"meta": meta, "model": sd}, tmp)
    digest = sha256_file(tmp)
    tmp.rename(path)
    side = dict(meta, file=path.name, sha256=digest, bytes=path.stat().st_size)
    path.with_suffix(".json").write_text(json.dumps(side, indent=1))
    return side


def load(path, *, expect_recipe=None, expect_tokenizer=None):
    """Verified load: the sidecar's SHA-256 must match, and fingerprints if given."""
    import torch
    from training.common.checkpoint import sha256_file
    path = Path(path)
    side = json.loads(path.with_suffix(".json").read_text())
    if sha256_file(path) != side["sha256"]:
        raise ValueError(f"{path.name}: SHA-256 does not match its .json")
    obj = torch.load(path, map_location="cpu", weights_only=True)
    meta = obj["meta"]
    if meta["format"] != FORMAT:
        raise ValueError(f"{path.name}: unknown format {meta['format']}")
    if expect_tokenizer and meta["tokenizer_sha256"] != expect_tokenizer:
        raise ValueError(f"{path.name}: trained with a different tokeniser")
    if expect_recipe and meta["recipe_sha256"] != expect_recipe:
        print(f"note: {path.name} comes from recipe {meta['recipe_sha256'][:12]}, this run uses {expect_recipe[:12]}")
    return obj["model"], meta


def soup(paths, out, *, name):
    """Uniform average of several portable weights files of the same model and tokeniser ('model soup').

    Meant for fine-tunes of one recipe from one starting point that differ only in data order; averaging
    reduces the large run-to-run variance seen in phase B. The result is an ordinary portable weights file whose
    source lists the inputs and their SHA-256."""
    import torch
    if len(paths) < 2:
        raise ValueError("a soup needs at least two inputs")
    acc, metas = None, []
    for p in paths:
        sd, meta = load(p)
        if metas and (meta["tokenizer_sha256"] != metas[0]["tokenizer_sha256"] or meta["model"] != metas[0]["model"]):
            raise ValueError(f"{Path(p).name}: different model or tokeniser")
        metas.append(dict(meta, file=str(p), sha256=json.loads(Path(p).with_suffix(".json").read_text())["sha256"]))
        if acc is None:
            acc = {k: v.to(torch.float64) for k, v in sd.items()}
        else:
            if sd.keys() != acc.keys():
                raise ValueError(f"{Path(p).name}: different parameters")
            for k, v in sd.items():
                acc[k] += v.to(torch.float64)
    avg = {k: (v / len(paths)).to(torch.float32) for k, v in acc.items()}
    return save(avg, out, name=name, recipe_sha256=metas[0]["recipe_sha256"], tokenizer_sha256=metas[0]["tokenizer_sha256"],
                model_cfg=metas[0]["model"], source={"soup_of": [{"file": m["file"], "sha256": m["sha256"],
                                                                  "recipe_sha256": m["recipe_sha256"]} for m in metas]})


def export_checkpoint(ckpt_path, out):
    import torch
    st = torch.load(ckpt_path, map_location="cpu", weights_only=False)
    fp = st.get("fingerprints", {})
    return save(from_checkpoint(st), out, name=fp.get("model", "boop"), recipe_sha256=fp.get("recipe_sha256"),
                tokenizer_sha256=fp.get("tokenizer_sha256"), model_cfg=(st.get("plan") or {}).get("model") or fp.get("model_config"),
                source={"checkpoint": Path(ckpt_path).name, "backend": st.get("backend"), "progress":
                        {k: v for k, v in st.get("progress", {}).items() if k != "counters"}},
                counters=st.get("progress", {}).get("counters"))


def main(argv=None):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("export")
    e.add_argument("checkpoint")
    e.add_argument("out")
    v = sub.add_parser("verify")
    v.add_argument("weights")
    s = sub.add_parser("soup")
    s.add_argument("out")
    s.add_argument("inputs", nargs="+")
    s.add_argument("--name", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "export":
        print(json.dumps(export_checkpoint(a.checkpoint, a.out), indent=1)[:2000])
    elif a.cmd == "soup":
        print(json.dumps(soup(a.inputs, a.out, name=a.name), indent=1)[:2000])
    else:
        sd, meta = load(a.weights)
        print(json.dumps({"ok": True, "tensors": len(sd), "parameters": meta["parameters"], "name": meta["name"]}))


if __name__ == "__main__":
    main()
