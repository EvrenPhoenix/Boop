"""
Plot Boop-1.6's training log: losses on the left, behaviour checks on the right, phases shaded.

    python training/boop-1.6/plot_loss.py runs/boop-1.6/log.json training/boop-1.6/logs/loss.png
"""

import json
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

BLUE, ORANGE, GREY, INK, MUTED = "#257de0", "#f47230", "#8a8f98", "#1f2328", "#59636e"
PHASES = [("1 comprehension", 0, 4500), ("2 context and copying", 4500, 9900), ("3 refinement", 9900, 15300),
          ("4 consolidation", 15300, 18000)]


def main(log_path, out_path, selected=None):
    rows = json.load(open(log_path))
    steps = [r["step"] for r in rows]
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.2), dpi=150)
    for ax in (a, b):
        for i, (name, lo, hi) in enumerate(PHASES):
            if i % 2:
                ax.axvspan(lo, hi, color="#f2f3f5", zorder=0)
        ax.spines[["top", "right"]].set_visible(False)
        ax.spines[["left", "bottom"]].set_color("#d0d7de")
        ax.tick_params(colors=MUTED, labelsize=8)
        ax.grid(axis="y", color="#eaeef2", linewidth=0.8)
        ax.set_xlabel("training step", color=MUTED, fontsize=9)
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{int(v):,}"))
        if selected is not None:
            ax.axvline(selected, color=INK, linewidth=1, linestyle=":", zorder=1)
    tr = [(r["step"], r["train"]) for r in rows if r["train"] is not None]
    a.plot([s for s, _ in tr], [v for _, v in tr], color=GREY, linewidth=1.5, label="training batches (mean since last check)")
    a.plot(steps, [r["val"] for r in rows], color=BLUE, linewidth=2, marker="o", markersize=3, label="v5 validation (reserved names and values)")
    a.plot(steps, [r["v4_val"] for r in rows], color=ORANGE, linewidth=2, linestyle="--", label="Boop-1.5's own validation split")
    a.set_yscale("log")
    a.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    a.yaxis.set_minor_formatter(FuncFormatter(lambda v, _: f"{v:g}" if v in (0.2, 0.3, 0.5, 2, 3) else ""))
    a.set_ylabel("loss on Boop's replies (nats per token)", color=MUTED, fontsize=9)
    a.set_title("Loss", loc="left", color=INK, fontsize=11)
    a.legend(frameon=False, fontsize=8, labelcolor=INK, loc="upper right")
    b.plot(steps, [100 * r["dev"] for r in rows], color=BLUE, linewidth=2, marker="o", markersize=3)
    b.set_ylim(50, 100)
    b.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}%"))
    b.set_ylabel("dev checks passed (greedy)", color=MUTED, fontsize=9)
    b.set_title("Behaviour checks on reserved values (70)", loc="left", color=INK, fontsize=11)
    for name, lo, hi in PHASES:
        b.text((lo + hi) / 2, 51.5, name, ha="center", va="bottom", fontsize=7, color=MUTED)
    if selected is not None:
        b.text(selected, 99, " selected", color=INK, fontsize=8, va="top")
    fig.tight_layout()
    fig.savefig(out_path)
    print("wrote", out_path)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else None)
