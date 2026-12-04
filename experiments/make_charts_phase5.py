"""Phase 5 charts, drawn from results/E36_before_after.json and results/E34_streams.json."""
import json
import sys
from pathlib import Path

import matplotlib
import matplotlib.ticker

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

# ---- added 2026-12-04: one chart for each Phase 5 result that had none (data unchanged, read from results/) ----
import numpy as np  # noqa: E402

S5 = "#f2a600"

# 3. E31: the 51 parts of the catalog - planes per part against the period T
e31 = J("E31_parts")["parts"]
fams = [("small", "pair, triple, 4-plane node", S2, "D"), ("inner", "inner nodes found in part 1 (E28b, E30)", S1, "o"),
        ("7-plane", "7-plane certified nodes", S3, "^"), ("11-plane", "11-plane certified nodes", S5, "s"),
        ("14-plane", "14-plane certified nodes", "#ee7fac", "P")]
fig, ax = plt.subplots(figsize=(8, 4))
for fam, lab, col, mk in fams:
    ps = [p for p in e31 if p["family"] == fam]
    xs = [p["size"] + (i - (len(ps) - 1) / 2) * 0.012 for i, p in enumerate(ps)]
    ax.scatter(xs, [p["T"] for p in ps], s=46, color=col, marker=mk, edgecolor="white", linewidth=1,
               label=f"{lab} ({len(ps)})", zorder=3)
ax.set_yscale("log")
ax.set_xticks(range(2, 15))
ax.set_xlabel("planes in the part")
ax.set_ylabel("period T of the part (log scale)")
ax.set_title("The 51 parts of the engine: every one is a certified two-state lock (E31)", loc="left", color=INK)
ax.legend(frameon=False, fontsize=8, loc="upper left")
done(fig, "p5_parts")

# 4. E32/E33 and E32f: how often each engine law held, for the committed sequential build, the absolute build and
#    direct addressing (2,000 seeded constructs each)
S = J("E32_E33_engine_laws")["summary"]
D = J("E32f_direct_addressing")
n = S["sequential"]["constructs"]
frac = lambda v: (v[0] / v[1]) if isinstance(v, list) else v / n
rows = [("E32a every write keeps exactly 2 states", "all_writes_two_state", D["direct"]["two_state"]),
        ("E32a carriers as predicted", "carrier_law", None),
        ("E32b writes combine linearly (XOR)", "linear", D["direct"]["linear"]),
        ("E32b rank as predicted", "rank_as_expected", None),
        ("E32b every pattern reachable", "all_patterns_reached", D["direct"]["bijective"]),
        ("E32c write-matrix rule (direct: identity)", "write_matrix_rule", D["direct"]["identity"]),
        ("E32d tied carriers reach both values", "tied_both_values", None),
        ("E32e class-word readout law", "readout_law", None),
        ("E33a parity readout unchanged by writes", "parity_invariant", n - D["parity"]["direct"]["changes"]),
        ("E33b every write shift even", "write_shifts_even", None),
        ("E33b profile rule", "profile_law", None)]
fig, ax = plt.subplots(figsize=(8.5, 5))
y = np.arange(len(rows))[::-1]
for (lab, key, dv), yy in zip(rows, y):
    a, b = frac(S["sequential"][key]), frac(S["absolute"][key])
    ax.plot([min(a, b), 1], [yy, yy], color=GRID, lw=1, zorder=1)
    ax.plot(a, yy + 0.18, "o", color=S2, ms=8, zorder=3, label="sequential build (committed)" if yy == y[0] else None)
    ax.plot(b, yy, "s", color=S1, ms=7, zorder=3, label="absolute build" if yy == y[0] else None)
    if dv is not None:
        ax.plot(dv / n, yy - 0.18, "^", color=S3, ms=8, zorder=3,
                label="direct addressing (E32f)" if yy == y[0] else None)
    if a < 0.999:
        ax.text(a - 0.006, yy + 0.24, f"{a * n:,.0f}", ha="right", va="bottom", fontsize=8, color=INK)
    if b < 0.999:
        ax.text(b - 0.006, yy - 0.06, f"{b * n:,.0f}", ha="right", va="top", fontsize=8, color=INK)
ax.set_yticks(y)
ax.set_yticklabels([r[0] for r in rows], fontsize=8.5)
ax.set_xlim(0.5, 1.02)
ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
ax.set_xlabel("share of the 2,000 constructs where the law held (E32d: of the 461 with tied carriers)")
ax.set_title("Engine laws: where the committed build failed, and direct addressing held everywhere", loc="left",
             color=INK)
ax.legend(frameon=False, fontsize=8, loc="lower left")
ax.grid(axis="y", visible=False)
done(fig, "p5_engine_laws")

# 5. E35: the 14 compiled quantum circuits against the engine's exact prediction
e35 = J("E35_quantum")["circuits"]
fig, axes = plt.subplots(1, 2, figsize=(9, 3.6))
x = np.arange(len(e35))
cols = [S1 if c["kind"] == "part" else S2 for c in e35]
axes[0].scatter(x, [c["tv"] for c in e35], c=cols, s=40, zorder=3)
axes[0].axhline(1e-9, color=INK2, lw=1, ls="--")
axes[0].text(13, 1.6e-9, "committed bound 1e−9", ha="right", fontsize=8, color=INK2)
axes[0].set_yscale("log")
axes[0].set_ylim(1e-15, 1e-7)
axes[0].set_ylabel("total variation from the engine")
axes[0].set_title("E35a: circuit = engine (simulated)", loc="left", color=INK, fontsize=10)
axes[1].scatter(x, [c["p"] for c in e35], c=cols, s=40, zorder=3)
axes[1].axhline(0.001, color=INK2, lw=1, ls="--")
axes[1].text(13, 0.004, "fail below p = 0.001", ha="right", fontsize=8, color=INK2)
axes[1].set_yscale("log")
axes[1].set_ylim(1e-4, 1.5)
axes[1].set_ylabel("chi-square p, 10,000 shots")
axes[1].set_title("E35b: shots through the engine = Born rule", loc="left", color=INK, fontsize=10)
for ax in axes:
    ax.set_xticks(x)
    ax.set_xticklabels([c["qubits"] for c in e35], fontsize=8)
    ax.set_xlabel("circuit (number = qubits)")
h = [plt.Line2D([], [], marker="o", ls="", color=S1, label="single part (4)"),
     plt.Line2D([], [], marker="o", ls="", color=S2, label="construct at one write (10)")]
fig.legend(handles=h, loc="lower center", ncol=2, frameon=False, fontsize=8.5)
fig.suptitle("The 14 amplitude-estimation circuits (13–23 qubits, up to 2,426 gates) against the engine", x=0.01,
             ha="left", color=INK, fontsize=11)
fig.tight_layout(rect=(0, 0.07, 1, 1))
done(fig, "p5_quantum_check")

# 6. E36: relationships between the three LLM statistics, before the engine and after it
rel = J("E36_before_after")["constructs"]
pairs = [("llm_entropy|llm_top1", "entropy & top-1"), ("llm_entropy|llm_gap", "entropy & gap"),
         ("llm_top1|llm_gap", "top-1 & gap")]
fig, ax = plt.subplots(figsize=(8, 3.6))
w = 0.36
xi = np.arange(len(pairs) * 2)
labs, before, after = [], [], []
for cn, cl in (("C5", "C5 (5 parts)"), ("C96", "C96 (96 planes)")):
    for k, l in pairs:
        labs.append(f"{l}\n{cl}")
        before.append(rel[cn]["relations"][k]["MI_before"])
        after.append(rel[cn]["relations"][k]["MI_after"])
ax.bar(xi - w / 2, before, w, color=INK2, edgecolor="white", linewidth=1.5, label="before the engine (input codes)")
ax.bar(xi + w / 2, after, w, color=S1, edgecolor="white", linewidth=1.5, label="after the engine (output states)")
for xx, v in zip(xi, after):
    ax.text(xx + w / 2, v + 0.08, f"{v:.3f}", ha="center", fontsize=7.5, color=INK)
ax.set_xticks(xi)
ax.set_xticklabels(labs, fontsize=7.5)
ax.set_ylabel("mutual information (bits)")
ax.set_ylim(0, 7)
ax.set_title("Before and after: relationships between inputs pass through the engine unchanged (E36)", loc="left",
             color=INK)
ax.legend(frameon=False, fontsize=8, loc="upper left")
done(fig, "p5_relations")
