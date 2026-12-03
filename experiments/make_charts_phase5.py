"""Phase 5 charts, drawn from results/E36_before_after.json and results/E34_streams.json."""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lab.record import RESULTS  # noqa: E402

CHARTS = ROOT / "charts"
CHARTS.mkdir(exist_ok=True)
S1, S2, S3, S4, INK, INK2, GRID = "#257de0", "#f47230", "#00b894", "#8e44ad", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": GRID, "axes.axisbelow": True, "figure.dpi": 150, "savefig.bbox": "tight"})
J = lambda n: json.loads((RESULTS / f"{n}.json").read_text())


def done(fig, name):
    fig.savefig(CHARTS / f"{name}.png")
    plt.close(fig)
    print("chart", name)


# 1. before -> after: input level vs output tick (as a fraction of the half cycle) for shaping constructs
e36 = J("E36_before_after")
fig, ax = plt.subplots(figsize=(7.5, 4))
for col, mk, ex in zip((S1, S2, S3), "os^", e36["shaping"]["examples"][:3]):
    lv = list(range(len(ex["ticks"])))
    frac = [t / ex["L2"] for t in ex["ticks"]]
    ax.plot(lv, frac, color=col, lw=2, marker=mk, ms=8,
            label=" + ".join(p.replace("inner", "i") for p in ex["parts"]))
ax.set_xticks(range(4))
ax.set_xlabel("input level (before the engine)")
ax.set_ylabel("output tick / half cycle (after)")
ax.set_ylim(0, 1)
ax.set_title("Shaping: constructs whose output tick rises with the input level", loc="left", color=INK)
ax.legend(frameon=False, fontsize=7.5, loc="upper left")
done(fig, "p5_shaping")

# 2. what the engine carries from each source: mean Hamming step between consecutive outputs (C5, sequential)
e34 = J("E34_streams")["results"]["C5/sequential"]
names = ["llm_entropy", "llm_top1", "llm_gap", "quantum_ae", "rng", "counter"]
labels = ["LLM\nentropy", "LLM\ntop-1", "LLM\ngap", "quantum\n(simulated)", "uniform\nRNG", "counter"]
vals = [e34[n]["mean_hamming_step"] for n in names]
fig, ax = plt.subplots(figsize=(7.5, 3.6))
bars = ax.bar(labels, vals, color=[S1, S1, S1, S4, S2, S3], width=0.6)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.03, f"{v:.2f}", ha="center", color=INK, fontsize=9)
ax.axhline(2, color=INK2, lw=1, ls="--")
ax.text(-0.45, 2.06, "expected for independent uniform input: 2 bits", ha="left", color=INK2, fontsize=8)
ax.set_ylim(0, 2.35)
ax.set_ylabel("mean bits changed per step")
ax.set_title("After the engine: how much the 4-bit state changes from one input to the next", loc="left", color=INK)
done(fig, "p5_sources")
