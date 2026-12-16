"""Plot the original log, including validation spikes and the selected step."""

import argparse
import json
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt

p = argparse.ArgumentParser()
p.add_argument("log", type=Path)
p.add_argument("out", type=Path)
args = p.parse_args()
rows = json.loads(args.log.read_text())
best = min(rows, key=lambda r: r["val"])
fig, ax = plt.subplots(figsize=(9, 4.8), layout="constrained")
ax.set_title("Boop-1.5     /     Reply prediction", loc="left", fontweight="bold", pad=14)
ax.set_ylabel("Cross-entropy (nats per reply token)")
ax.set_xlabel("Completed optimiser updates")
ax.grid(axis="y", alpha=0.23)
ax.spines[["top", "right"]].set_visible(False)
for key, label, colour in [
    ("train", "Training, 100-step mean", "#7043bc"),
    ("val", "Full validation split", "#147766"),
]:
    ax.plot([r["step"] for r in rows], [r[key] for r in rows], marker=".", label=label, c=colour)
ax.axvline(best["step"], color="#b33d72", ls="--", label=f'Best validation at {best["step"]:,}')
ax.legend(frameon=False)
fig.savefig(args.out, dpi=170)
