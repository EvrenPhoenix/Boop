"""
Does 8-bit storage keep Boop-1.7's quality? Compare the 32-bit weights with the same weights after
the browser's int8 round trip (symmetric, one scale per output row; see src/boop/export.py).

    python evaluations/boop-1.7/quantisation.py --weights models/boop-1.7/boop-1.7.pt \
        --probes-dir DATA/v6 --dialogue-val DATA/v6/val.txt --out runs/eval/quantisation

The decision uses the development probes and development dialogue only, and the rule was fixed
before any result was seen: offer the int8 download only if

1. its sampled pass rate on the development probes is no more than 1.5 percentage points below the
   32-bit weights', and
2. its bits per byte on the validation dialogue is no more than 1% higher, and
3. its greedy replies match the 32-bit weights' on at least 90% of the development probes.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

import torch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from boop.export import dequantise_rows, quantise_rows  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--weights", required=True)
    ap.add_argument("--probes-dir", required=True)
    ap.add_argument("--dialogue-val", required=True)
    ap.add_argument("--threads", type=int, default=1)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    ck = torch.load(a.weights, map_location="cpu", weights_only=False)
    state = dict(ck["model"])
    for k, t in state.items():
        if t.dim() == 2 and k != "lm_head.weight":
            state[k] = dequantise_rows(*quantise_rows(t))
    state["lm_head.weight"] = state["tok_emb.weight"]
    q_path = out / "int8-roundtrip.pt"
    torch.save({"model": state, "config": ck["config"]}, q_path)
    subprocess.run([sys.executable, str(ROOT / "evaluations/boop-1.7/evaluate.py"), "--set", "dev",
                    "--probes-dir", a.probes_dir, "--model", f"fp32={a.weights}", "--model", f"int8={q_path}",
                    "--bpb", f"dialogue={a.dialogue_val}", "--threads", str(a.threads), "--out", str(out)],
                   check=True)
    res = json.loads((out / "results.json").read_text())
    s = {x["model"]: x for x in res["summaries"]}
    g32 = {r["id"]: r["greedy"] for r in res["rows"]["fp32"]}
    g8 = {r["id"]: r["greedy"] for r in res["rows"]["int8"]}
    same = sum(g32[k] == g8[k] for k in g32) / len(g32)
    drop = s["fp32"]["sampled"] - s["int8"]["sampled"]
    bpb_rise = res["bits_per_byte"]["int8"]["dialogue"] / res["bits_per_byte"]["fp32"]["dialogue"] - 1
    ok = drop <= 0.015 and bpb_rise <= 0.01 and same >= 0.90
    verdict = dict(sampled_fp32=s["fp32"]["sampled"], sampled_int8=s["int8"]["sampled"],
                   greedy_fp32=s["fp32"]["greedy"], greedy_int8=s["int8"]["greedy"],
                   bpb_fp32=res["bits_per_byte"]["fp32"]["dialogue"], bpb_int8=res["bits_per_byte"]["int8"]["dialogue"],
                   identical_greedy_replies=same, offer_int8=ok)
    (out / "verdict.json").write_text(json.dumps(verdict, indent=1) + "\n")
    print(json.dumps(verdict, indent=1))
    q_path.unlink()


if __name__ == "__main__":
    main()
