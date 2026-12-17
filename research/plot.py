"""Regenerate the error trade-off from the stored threshold sweep."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

ROOT = Path(__file__).resolve().parent
report = json.loads((ROOT / "metrics.json").read_text())
run = report["test"]
sweep = report["sweep"]
x = [r["threshold"] for r in sweep]
teal, amber, dark = "#007568", "#a64a13", "#142f43"
fig, ax = plt.subplots(figsize=(10, 5), facecolor="#f7faf9")
fig.subplots_adjust(left=.095, bottom=.24, right=.94, top=.76)
fig.text(.055, .89, "Que change le seuil de classification ?", color=dark, fontsize=19, weight="bold")
fig.text(.055, .82, "PneumoniaMNIST   /   624 radiographies de test   /   Régression logistique", color=dark)
ax.set(xlim=(0, 1), ylim=(0, 1.04))
ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
ax.tick_params(length=0, pad=7, colors=dark)
ax.grid(axis="y", color="#dfe7e4")
ax.spines[:].set_visible(False)
ax.axvline(run["threshold"], linestyle="--", color=dark, linewidth=1)
for name, field, color in [("Sensibilité", "sensitivity", teal), ("Spécificité", "specificity", amber)]:
    ax.plot(x, [r[field] for r in sweep], linewidth=2.6, color=color)
    ax.scatter([run["threshold"]], [run[field]], s=72, color=color, zorder=4, edgecolor="white")
    value = f"{100*run[field]:.1f}".replace(".", ",")
    fig.text(.095 if field == "sensitivity" else .38, .075, f"{name}   {value} %", color=color, weight="bold", fontsize=12)
fig.text(.67, .075, "Seuil de validation   0,43", color=dark, weight="bold", fontsize=12)
ax.set_xlabel("Seuil de décision", labelpad=6, color=dark)
fig.savefig(ROOT / "thresholds.png", dpi=144)
