"""Tiny random-weight fixture for the Boop 2 browser engine tests (not Boop 2's weights).

    python scripts/make_model2_fixture.py --tokenizer TOKENIZER_JSON

Exports a 2-layer model in format version 4 (f32, int8 and int4) to web/tests/fixtures/boop2-tiny/
and records PyTorch logits for the dequantised weights, so the TypeScript engine can be checked
without the real model.
"""

import argparse
import json
import sys
from pathlib import Path

import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from boop import bpe2, export2, model2, quant2  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tokenizer", required=True)
    ap.add_argument("--out", default=str(ROOT / "web/tests/fixtures/boop2-tiny"))
    a = ap.parse_args()
    tok = bpe2.Bpe2(a.tokenizer, expect_vocab=None)
    cfg = model2.Config(
        vocab=tok.vocab_size, width=64, layers=2, heads=4, head_dim=16, ffn=128, context=128
    )
    torch.manual_seed(7)
    m = model2.Boop2(cfg)
    m.reset_parameters(seed=7)
    with torch.no_grad():
        for p in m.parameters():  # larger weights so the logits are not all near zero
            if p.dim() == 2:
                p.mul_(4)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    wpath = out / "tiny.pt"
    torch.save(m.state_dict(), wpath)
    turns = [("user", "Hello, I'm Zoë 🙂"), ("assistant", "Hi Zoë!"), ("user", "What's 12 + 30?")]
    ids = tok.chat(turns)[0]
    ref = {"prompt_ids": ids, "turns": turns, "formats": {}}
    for fmt in ("f32", "int8", "int4"):
        export2.export(
            str(wpath), a.tokenizer, fmt, out, model_id="boop2-tiny", shard_mb=1, config=cfg
        )
        st = quant2.quantised_state(m.state_dict(), fmt)
        mm = model2.Boop2(cfg)
        mm.load_state_dict(st)
        mm.eval()
        seq = list(ids)
        with torch.no_grad():
            T = len(seq)
            lg = mm(torch.tensor([seq]), torch.arange(T)[None], torch.ones(1, T, dtype=torch.long))[
                0, -1
            ]
            greedy = []
            for _ in range(12):
                T = len(seq)
                g = mm(
                    torch.tensor([seq]), torch.arange(T)[None], torch.ones(1, T, dtype=torch.long)
                )[0, -1]
                nxt = int(g.argmax())
                greedy.append(nxt)
                seq.append(nxt)
        ref["formats"][fmt] = {"logits": [round(float(v), 6) for v in lg], "greedy": greedy}
    wpath.unlink()
    (out / "reference.json").write_text(json.dumps(ref))
    print("fixture written", sorted(p.name for p in out.iterdir()))


if __name__ == "__main__":
    main()
