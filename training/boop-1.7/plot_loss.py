"""
Plot Boop-1.7's training from the coordinator's and the worker's logs.

    python training/boop-1.7/plot_loss.py --coordinator coordinator.log --worker worker.log --out loss.png

Top: training loss of each machine's batches against the merged token count. Bottom: bits per byte
of the held-out books and dialogue, measured by the coordinator. The phase boundaries come from
plan.json.
"""

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
INK, MUTED, GRID = "#1f2328", "#59636e", "#d8dee4"
BLUE, ORANGE, GREEN = "#2a6fdb", "#d9730d", "#2f8a4c"


def read(path):
    steps, evals = [], []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.startswith("{"):
            continue
        rec = json.loads(line)
        if "loss" in rec and "global_tokens_est" in rec:
            steps.append(rec)
        elif "eval" in rec:
            evals.append(rec)
    return steps, evals


def smooth(xs, k=10):
    out, acc = [], []
    for x in xs:
        acc.append(x)
        acc = acc[-k:]
        out.append(sum(acc) / len(acc))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--coordinator", required=True)
    ap.add_argument("--worker", action="append", default=[])
    ap.add_argument("--plan", default=str(HERE / "plan.json"))
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    plan = json.loads(Path(a.plan).read_text())
    c_steps, c_evals = read(a.coordinator)
    w_steps = [s for w in a.worker for s in read(w)[0]]

    fig, (top, bottom) = plt.subplots(2, 1, figsize=(9, 6.5), sharex=True, gridspec_kw={"height_ratios": [3, 2]})
    for ax in (top, bottom):
        ax.grid(color=GRID, linewidth=0.6)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color(MUTED)
        ax.tick_params(colors=MUTED, labelsize=9)
        edge = 0
        for ph in plan["phases"][:-1]:
            edge += ph["tokens"] / 1e6
            ax.axvline(edge, color=MUTED, linewidth=0.8, linestyle=(0, (3, 3)))
    edge = 0
    for ph in plan["phases"]:
        top.text(edge + 2, 1.02, ph["name"], transform=top.get_xaxis_transform(), color=MUTED, fontsize=8)
        edge += ph["tokens"] / 1e6

    for steps, label, colour in ((c_steps, "Local Xeon (coordinator, bfloat16)", BLUE),
                                 (w_steps, "Camber XXSmall (worker, float32)", ORANGE)):
        if steps:
            # Where a machine was not training (Camber's node stopped, or a log was lost), leave a gap.
            steps = sorted(steps, key=lambda r: r["global_tokens_est"])
            segments, seg = [], [steps[0]]
            for prev, r in zip(steps, steps[1:]):
                if r["global_tokens_est"] - prev["global_tokens_est"] > 2_000_000:
                    segments.append(seg)
                    seg = []
                seg.append(r)
            segments.append(seg)
            for i, seg in enumerate(segments):
                top.plot([r["global_tokens_est"] / 1e6 for r in seg], smooth([r["loss"] for r in seg]),
                         color=colour, linewidth=1.6, label=label if i == 0 else None)
    top.set_ylabel("Training loss (nats per token)", color=INK, fontsize=9)
    top.legend(frameon=False, fontsize=8, loc="upper right")

    # Evaluation records carry the step only: take the merged token count logged at that step.
    tokens_at = {r["step"]: r["global_tokens_est"] for r in c_steps}
    logged = sorted(tokens_at)
    for e in c_evals:
        before = [s for s in logged if s <= e["step"]]
        if before:
            e["global_tokens_est"] = tokens_at[before[-1]]
    for key, label, colour in (("books", "Held-out books", GREEN), ("dialogue", "Held-out dialogue", BLUE)):
        pts = [(e["global_tokens_est"] / 1e6 if "global_tokens_est" in e else None, e["eval"][key]["bpb"])
               for e in c_evals if key in e["eval"]]
        pts = [p for p in pts if p[0] is not None]
        if pts:
            bottom.plot(*zip(*pts), color=colour, linewidth=1.6, marker="o", markersize=4, label=label)
    bottom.set_ylabel("Bits per byte (24 fixed windows)", color=INK, fontsize=9)
    bottom.set_xlabel("Tokens trained, merged across both machines (millions)", color=INK, fontsize=9)
    bottom.legend(frameon=False, fontsize=8, loc="upper right")
    bottom.set_xlim(0, sum(ph["tokens"] for ph in plan["phases"]) / 1e6 * 1.02)
    fig.suptitle("Boop-1.7 training", color=INK, fontsize=11, x=0.08, ha="left")
    fig.tight_layout()
    fig.savefig(a.out, dpi=150)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
