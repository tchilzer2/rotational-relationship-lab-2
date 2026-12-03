"""Phase 6 charts, from results/E37_E39_fields.json, results/E40_accuracy.json and the data sheets."""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lab.qfields import plane_field, spectrum_exact  # noqa: E402
from lab.record import RESULTS  # noqa: E402

CHARTS = ROOT / "charts"
CHARTS.mkdir(exist_ok=True)
S1, S2, S3, INK, INK2, GRID = "#257de0", "#f47230", "#00b894", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": GRID, "axes.axisbelow": True, "figure.dpi": 150, "savefig.bbox": "tight"})
J = lambda n: json.loads((RESULTS / f"{n}.json").read_text())


def done(fig, name):
    fig.savefig(CHARTS / f"{name}.png")
    plt.close(fig)
    print("chart", name)


# 1. E37: the spectral readout of plane 257's Hit field (equal to the gate-by-gate measurement to 1e-15, E37a)
e37 = J("E37_E39_fields")["E37"]["257"]
P = spectrum_exact(plane_field(257, "hit"))
k = np.arange(256)
fig, ax = plt.subplots(figsize=(8, 3.8))
ax.vlines(k[P > 1e-15], 0, P[P > 1e-15], color=S1, lw=1.6)
ax.set_yscale("log")
ax.set_ylim(1e-6, 1.5)
mid = e37["P_mid"]
ax.plot([128], [mid], "o", color=S2, ms=8, zorder=3)
ax.annotate(f"k = 128: P = {mid:.7f} = (2·h(−771)/256)², with class number h = 6", (128, mid), (128, 0.4),
            ha="center", color=INK, fontsize=9, bbox=dict(fc="white", ec="none", pad=1),
            arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))
ax.plot([0], [e37["P_zero"]], "o", color=S3, ms=8, zorder=3)
ax.annotate("k = 0: P = (1 − 2·86/256)²", (0, e37["P_zero"]), (6, 0.12), color=INK, fontsize=9,
            bbox=dict(fc="white", ec="none", pad=1))
ax.set_xlim(-4, 260)
ax.set_xlabel("measured frequency k (every odd k has probability exactly 0)")
ax.set_ylabel("probability (log scale)")
ax.set_title("Plane 257 on 8 qubits: the measurement returns its class number", loc="left", color=INK)
done(fig, "p6_class_number_readout")

# 2. E40: readout mitigation with the mixed-family CSE ladder, per held-out circuit
e40 = J("E40_accuracy")["E40a"]["mixed_ladder"]["held_out"]
raw = [r["tv_raw"] for r in e40]
mit = [r["tv_mitigated"] for r in e40]
flo = np.mean([r["tv_noiseless_shots"] for r in e40])
x = np.arange(len(e40))
fig, ax = plt.subplots(figsize=(8, 3.6))
ax.plot(x, raw, "o", color=S2, ms=7, label="before mitigation")
ax.plot(x, mit, "s", color=S1, ms=7, label="after (rates fitted on the CSE ladder)")
ax.axhline(flo, color=INK2, lw=1, ls="--")
ax.text(len(e40) - 0.5, flo + 0.006, "sampling alone, no noise", ha="right", color=INK2, fontsize=8)
ax.set_ylim(0, max(raw) * 1.15)
ax.set_xlabel("held-out circuit (24 product fields at seeded writes)")
ax.set_ylabel("total variation from the exact answer")
ax.set_title("Readout noise corrected with CSE known-answer circuits (simulated)", loc="left", color=INK)
ax.legend(frameon=False, loc="center right", fontsize=8.5)
done(fig, "p6_mitigation")

# 3. E38c: field dials - best reachable probability per target frequency vs the unwritten field (17 x 257, Hit)
sh = J("E37_E39_fields")["E38"]["shaping"]["hit"]
best, base = np.array(sh["best_per_k"]), np.array(sh["unwritten_per_k"])
fig, ax = plt.subplots(figsize=(8, 3.8))
ax.vlines(k - 0.25, 0, base, color=INK2, lw=1.2, label="unwritten field")
ax.vlines(k + 0.25, 0, best, color=S1, lw=1.2, label="best write for that frequency")
ax.set_xlim(-4, 260)
ax.set_xlabel("target frequency k")
ax.set_ylabel("probability of reading k")
ax.set_title("Field dials: what writes can put on each frequency (planes 17 × 257, Hit fields)", loc="left",
             color=INK)
ax.set_ylim(0, 0.125)
ax.legend(frameon=False, fontsize=8.5, loc="upper center", ncol=2)
done(fig, "p6_field_dials")

# 4. E42: the plane-17 Hit-field readout on real IBM hardware (readout-mitigated) against the exact answer
hw = J("E42_hardware")["runs"]
exact = spectrum_exact(plane_field(17, "hit"))
fig, ax = plt.subplots(figsize=(8, 3.8))
kk = np.arange(16)
w = 0.27
ax.bar(kk - w, exact, w, color=INK2, label="exact (engine)")
for col, r in zip((S1, S2), sorted(hw, key=lambda r: r["backend"])):
    ax.bar(kk + (0 if r["backend"] == "ibm_kingston" else w), r["mitigated"]["spec_hit"], w, color=col,
           label=f"{r['backend']} (h ≈ {r['h_estimate']:.2f})")
ax.axhline(1 / 16, color=INK2, lw=0.8, ls=":")
ax.annotate("k = 8: P = (2h/16)², class number h = 2", (8, 0.0625), (8, 0.17), ha="center", fontsize=9, color=INK,
            arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))
ax.set_xticks(kk)
ax.set_xlabel("measured frequency k (exact: every odd k is 0)")
ax.set_ylabel("probability")
ax.set_title("Plane 17 on real IBM quantum computers (8,192 shots, readout-mitigated)", loc="left", color=INK)
ax.legend(frameon=False, fontsize=8.5, loc="upper left")
done(fig, "p6_hardware")

# 5. E43 D3 / E45: one exact answer, sixteen circuits - the error of each move, in two separate jobs
mv = J("E44_hardware_analysis")["summary"]["moves"]
e43 = J("E43_hardware")["results"]
fig, axes = plt.subplots(1, 2, figsize=(9, 3.6), sharey=True)
oo = np.arange(16)
for ax, kind, title in zip(axes, ("hit", "class"), ("Hit field", "class field")):
    for o in oo[oo % 4 == 3]:
        ax.axvspan(o - 0.45, o + 0.45, color=GRID, lw=0)
    ax.plot(oo, mv[kind]["tv_D3"], "o", color=S1, ms=6, label="job 1 (D3)")
    ax.plot(oo, mv[kind]["tv_E45"], "s", color=S2, ms=6, label="job 2 (E45, replication)")
    avg = e43["D3"][kind]["tv_average"]
    single = e43["D3"][kind]["tv_single_65536"]
    ax.axhline(single, color=INK2, lw=1, ls="--", label="one unmoved circuit, 65,536 shots")
    ax.axhline(avg, color=S3, lw=1.6, label="average of the 16 moves (65,536 shots)")
    ax.set_xticks(oo)
    ax.set_xlabel("move o (shaded: o ≡ 3 mod 4)")
    ax.set_title(title, loc="left", color=INK, fontsize=10)
    ax.set_ylim(0, 0.16)
axes[0].set_ylabel("total variation from the exact answer")
h, l = axes[0].get_legend_handles_labels()
fig.suptitle("Same exact answer, same gates: each move's error on ibm_kingston, and what averaging does", x=0.01,
             ha="left", color=INK, fontsize=11)
fig.tight_layout(rect=(0, 0.08, 1, 1))
fig.legend(h, l, loc="lower center", ncol=4, frameon=False, fontsize=8)
done(fig, "p6_moves")
