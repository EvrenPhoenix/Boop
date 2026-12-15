"""Plot training curves from logs/train_log.csv to logs/loss.png."""

import csv
import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = os.path.dirname(os.path.abspath(__file__))


def main():
    steps, step_loss, ev_it, ev_tr, ev_va, lr_it, lrs = [], [], [], [], [], [], []
    with open(os.path.join(ROOT, "logs", "train_log.csv")) as f:
        for r in csv.DictReader(f):
            it = int(r["iter"])
            if r["kind"] == "step":
                steps.append(it)
                step_loss.append(float(r["train_loss"]))
                lr_it.append(it)
                lrs.append(float(r["lr"]))
            else:
                ev_it.append(it)
                ev_tr.append(float(r["train_loss"]))
                ev_va.append(float(r["val_loss"]))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.5), gridspec_kw={"width_ratios": [2.2, 1]})
    ax1.plot(steps, step_loss, color="#c9c9d6", lw=1, label="training batch loss")
    ax1.plot(ev_it, ev_tr, color="#3b6fd4", lw=2, label="train loss (eval)")
    ax1.plot(ev_it, ev_va, color="#e0559a", lw=2, label="validation loss")
    ax1.axhline(math.log(96), color="#888", ls=":", lw=1)
    ax1.text(ev_it[-1] if ev_it else 0, math.log(96) + 0.05, "random guessing (ln 96)", ha="right",
             fontsize=8, color="#666")
    phases_path = os.path.join(ROOT, "logs", "phases.json")
    if os.path.exists(phases_path):
        import json
        for ph in json.load(open(phases_path)):
            if ph["start_iter"] > 0:
                for ax in (ax1, ax2):
                    ax.axvline(ph["start_iter"], color="#999", ls="--", lw=1)
                ax1.text(ph["start_iter"] + 60, 2.6, ph["name"], fontsize=8, color="#555", va="top")
    ax1.set_xlabel("training step")
    ax1.set_ylabel("cross-entropy loss, nats per character (log scale)")
    ax1.set_title("Boop-1 training loss")
    ax1.set_yscale("log")
    ax1.set_ylim(0.15, 6)
    ax1.set_yticks([0.2, 0.3, 0.5, 1, 2, 4])
    ax1.set_yticklabels(["0.2", "0.3", "0.5", "1", "2", "4"])
    ax1.minorticks_off()
    ax1.grid(alpha=0.3)
    ax1.legend(frameon=False, loc="center right")
    for side in ("top", "right"):
        ax1.spines[side].set_visible(False)

    ax2.plot(lr_it, lrs, color="#3b6fd4", lw=2)
    ax2.set_xlabel("training step")
    ax2.set_ylabel("learning rate")
    ax2.set_title("Learning-rate schedule")
    ax2.grid(alpha=0.3)
    for side in ("top", "right"):
        ax2.spines[side].set_visible(False)

    fig.tight_layout()
    out = os.path.join(ROOT, "logs", "loss.png")
    fig.savefig(out, dpi=150)
    print(f"saved {out}")


if __name__ == "__main__":
    main()
