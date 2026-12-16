"""
Plot Boop-1.1's training curves from its train_log.csv.

    python training/boop-1.1/plot_loss.py                       # training/boop-1.1/logs -> runs/boop-1.1-loss.png
    python training/boop-1.1/plot_loss.py --log runs/boop-1.1/train_log.csv --out runs/boop-1.1/loss.png

Left: the loss on Boop's lines in the held-out validation split, with the training batch loss behind it.
Right: the forgetting check, the loss on Boop's lines in Boop-1's own validation split (renamed),
against Boop-1's value on the same text.
"""

import argparse
import csv
import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))

SERIES_1 = "#257de0"   # Boop-1.1
SERIES_2 = "#f47230"   # Boop-1 reference
TEXT = "#191919"
TEXT_2 = "#666666"
GRID = "#e6e6e6"
BATCH = "#c8c8d0"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", default=os.path.join(HERE, "logs", "train_log.csv"))
    ap.add_argument("--phases", default=None, help="phases.json (default: next to the log)")
    ap.add_argument("--out", default=os.path.join(REPO, "runs", "boop-1.1-loss.png"))
    args = ap.parse_args()

    st, sl, ev, ev_val, rt, rt_val = [], [], [], [], [], []
    with open(args.log) as f:
        for r in csv.DictReader(f):
            it = int(r["iter"])
            if r["kind"] == "step":
                st.append(it)
                sl.append(float(r["train_loss"]))
            else:
                ev.append(it)
                ev_val.append(float(r["val_boop_loss"]))
                if r.get("retention_boop_loss"):
                    rt.append(it)
                    rt_val.append(float(r["retention_boop_loss"]))
    baseline = rt_val[0] if rt and rt[0] == 0 else None

    plt.rcParams.update({"font.size": 9, "axes.edgecolor": GRID, "axes.labelcolor": TEXT_2,
                         "xtick.color": TEXT_2, "ytick.color": TEXT_2, "text.color": TEXT})
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.6), gridspec_kw={"width_ratios": [1.6, 1]})
    for ax in (a1, a2):
        ax.grid(True, color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        ax.set_xlabel("training step")

    a1.plot(st, sl, color=BATCH, lw=1)
    a1.plot(ev, ev_val, color=SERIES_1, lw=2, marker="o", ms=3)
    a1.set_yscale("log")
    ticks = [0.2, 0.3, 0.4, 0.6, 1.0, 1.6]
    a1.set_yticks(ticks)
    a1.set_yticklabels([f"{t:g}" for t in ticks])
    a1.minorticks_off()
    a1.set_ylabel("loss on Boop's lines, nats per character (log scale)")
    a1.set_title("Boop-1.1: held-out validation loss", loc="left", fontsize=11, color=TEXT)
    a1.annotate(f"validation  {ev_val[-1]:.3f}", (ev[-1], ev_val[-1]), xytext=(-4, -14),
                textcoords="offset points", ha="right", color=TEXT, fontsize=9)
    a1.annotate(f"start (Boop-1)  {ev_val[0]:.3f}", (ev[0], ev_val[0]), xytext=(10, -16),
                textcoords="offset points", va="center", color=TEXT, fontsize=9)
    a1.text(st[len(st) // 3], max(sl[len(sl) // 3:]) * 1.05, "training batches", color=TEXT_2, fontsize=8)

    a2.plot(rt, rt_val, color=SERIES_1, lw=2, marker="o", ms=3)
    if baseline is not None:
        a2.axhline(baseline, color=SERIES_2, lw=2, ls="--")
        a2.annotate(f"Boop-1  {baseline:.3f}", (rt[-1], baseline), xytext=(0, 6), textcoords="offset points",
                    ha="right", color=TEXT, fontsize=9)
    lo, hi = min(rt_val + [baseline or rt_val[0]]), max(rt_val)
    a2.set_ylim(lo - 0.12 * (hi - lo), hi + 0.05 * (hi - lo))
    a2.annotate(f"Boop-1.1  {rt_val[-1]:.3f}", (rt[-1], rt_val[-1]), xytext=(0, -16),
                textcoords="offset points", ha="right", color=TEXT, fontsize=9)
    a2.set_ylabel("loss on Boop's lines, nats per character")
    a2.set_title("Forgetting check: Boop-1's own validation text", loc="left", fontsize=11, color=TEXT)

    phases_path = args.phases or os.path.join(os.path.dirname(os.path.abspath(args.log)), "phases.json")
    if os.path.exists(phases_path):
        for ph in json.load(open(phases_path)):
            if ph["steps"][0] > 0:
                for ax in (a1, a2):
                    ax.axvline(ph["steps"][0], color="#999999", ls=":", lw=1)
            a1.text(ph["steps"][0] + 80, 1.0, ph["name"], fontsize=8, color=TEXT_2, va="bottom")

    fig.tight_layout()
    out = os.path.abspath(args.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    fig.savefig(out, dpi=200, facecolor="white")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
