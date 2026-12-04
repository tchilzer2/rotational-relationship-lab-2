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


# ---- added 2026-12-04: one chart for each Phase 6 result that had none (data unchanged, read from results/) ----
S4, S5 = "#f2a600", "#ee7fac"

# 6. E42 + E43: the class number read on every hardware job, as a share of the exact value
e42 = J("E42_hardware")["runs"]
e43 = J("E43_hardware")["results"]
jobs = [(f"Part C\n{r['backend'].replace('ibm_', '')}", 17, r["h_estimate"], 2) for r in sorted(e42, key=lambda r: r["backend"])]
jobs += [(f"{r['part']}\n{r['backend'].replace('ibm_', '')}", 17, r["h_estimate"], 2) for r in e43["D1_D2"]]
jobs += [("D4\nkingston", 257, e43["D4"]["h_estimate"], 6)]
fig, ax = plt.subplots(figsize=(8, 3.9))
x = np.arange(len(jobs))
ratio = [h / ex for _, _, h, ex in jobs]
for xx, (lab, p, h, ex), r in zip(x, jobs, ratio):
    col, mk = (S1, "o") if p == 17 else (S2, "s")
    ax.plot([xx, xx], [1, r], color=GRID, lw=1.5, zorder=1)
    ax.plot(xx, r, mk, color=col, ms=9, zorder=3)
    ax.text(xx, r - 0.1, f"h ≈ {h:.2f}" + ("" if p == 17 else f" (exact {ex})"), ha="center", va="top",
            fontsize=8.5, color=INK)
ax.axhline(1, color=INK2, lw=1, ls="--")
ax.set_xticks(x)
ax.set_xticklabels([j[0] for j in jobs], fontsize=8.5)
ax.set_ylim(0, 2.5)
ax.set_xlim(-0.6, len(jobs) - 0.4)
ax.set_ylabel("class number read / exact")
h = [plt.Line2D([], [], marker="o", ls="", color=S1, label="plane 17, 4 qubits: h(−51) = 2"),
     plt.Line2D([], [], marker="s", ls="", color=S2, label="plane 257, 8 qubits: h(−771) = 6 (D4a failed)"),
     plt.Line2D([], [], ls="--", color=INK2, label="exact class number (ratio 1)")]
ax.legend(handles=h, frameon=False, fontsize=8, loc="upper left")
ax.set_title("Every IBM hardware job: the class number read by measurement (E42, E43)", loc="left", color=INK)
done(fig, "p6_hardware_jobs")

# 7. E44: the three dials on every hardware readout - error before and after
rd = J("E44_hardware_analysis")["readouts"]
fig, axes = plt.subplots(1, 3, figsize=(10, 3.7), sharex=True, sharey=True)
for ax, (key, title) in zip(axes, (("tv_postselect", "post-selection on the parity qubit"),
                                   ("tv_leak_inversion", "leak inversion"), ("tv_mirror", "mirror average"))):
    pts = [(r["tv"], r[key]) for r in rd if r.get(key) is not None]
    better = sum(a < b for b, a in pts)
    ax.plot([0, 0.45], [0, 0.45], color=INK2, lw=1, ls="--")
    ax.scatter([b for b, a in pts], [a for b, a in pts], s=22, color=S1, edgecolor="white", linewidth=0.6, zorder=3)
    ax.set_title(f"{title}\nimproved {better} of {len(pts)}", loc="left", color=INK, fontsize=9.5)
    ax.set_xlabel("error before (total variation)")
    ax.set_xlim(0, 0.45)
    ax.set_ylim(0, 0.45)
    ax.set_aspect("equal")
axes[0].set_ylabel("error after")
axes[0].text(0.3, 0.05, "below the line:\nthe dial helped", fontsize=8, color=INK2, ha="center")
fig.suptitle("Dials on real hardware: each point is one hardware readout (E44)", x=0.01, ha="left", color=INK,
             fontsize=11)
fig.tight_layout(rect=(0, 0, 1, 0.92))
done(fig, "p6_dials_hardware")

# 8. E41b: the CSE catalog of 2,619,785 constructs - time-channel parts and ordered output bits
hist = J("E41_cse")["E41b"]["histogram"]
tp = range(4)
none = [sum(h["count"] for h in hist if h["time_parts"] == t and h["ordered_bits"] == 0) for t in tp]
two = [sum(h["count"] for h in hist if h["time_parts"] == t and h["ordered_bits"] == 2) for t in tp]
fig, ax = plt.subplots(figsize=(8, 3.8))
w = 0.36
xt = np.arange(4)
ax.bar(xt - w / 2, none, w, color=INK2, edgecolor="white", linewidth=1.5, label="no ordered output bits")
ax.bar(xt + w / 2, [v if v else np.nan for v in two], w, color=S1, edgecolor="white", linewidth=1.5,
       label="2 ordered output bits")
for xx, v in zip(xt, two):
    ax.text(xx + w / 2, (v or 1) * 1.25, f"{v:,}" if v else "0", ha="center", fontsize=8.5, color=INK)
for xx, v in zip(xt, none):
    ax.text(xx - w / 2, v * 1.25, f"{v:,}", ha="center", fontsize=8.5, color=INK)
ax.set_yscale("log")
ax.set_ylim(1, 3e8)
ax.set_xticks(xt)
ax.set_xticklabels([f"{t} part{'s' if t != 1 else ''} on\nthe time channel" for t in tp])
ax.set_ylabel("constructs (log scale)")
ax.text(3.55, 4e7, "3 ordered bits: 0 of 2,619,785\n(E41c: 0 of 2,838 with 3 time parts)", ha="right",
        fontsize=8.5, color=INK)
ax.set_title("The CSE catalog: no construct gives 3 ordered output bits (E41b, E41c)", loc="left", color=INK)
ax.legend(frameon=False, fontsize=8, loc="upper left")
done(fig, "p6_cse_catalog")
