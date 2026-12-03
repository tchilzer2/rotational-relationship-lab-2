"""E35 - quantum verification (E35a) and the quantum loop (E35b). Exact simulation; no hardware.

E35a: for small parts and constructs (L <= 1024), the marked set is every t in [0, 2^n) with t mod L admissible
(2^n >= L). The engine gives a = |marked| / 2^n exactly; the circuit is compiled to OpenQASM 2.0
(lab/qcompile.compile_amplitude_estimation, m = 4 evaluation qubits) and executed gate by gate by the statevector
simulator; its output distribution is compared with canonical_distribution(a, 16). Every write of every construct is
compiled separately, so a write changes the oracle.
E35b: 10,000 seeded shots per circuit are fed into the engine (outcome y in [0,16) -> 4 Gray-coded write bits of the
5-part construct C5) and the output histogram is tested against the exact Born distribution pushed through the
(bijective) engine with a chi-square test (bins with expected count < 5 merged).
Usage: python experiments/e35_quantum.py
"""
import math
import sys
import time
from pathlib import Path

import numpy as np
from scipy.stats import chi2

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab.engine import Construct, all_writes, run_stream  # noqa
from lab.inputs import gray  # noqa
from lab.parts import catalog  # noqa
from lab.qcompile import canonical_distribution, compile_amplitude_estimation, simulate_qasm  # noqa
from lab.record import RESULTS, save  # noqa

t0 = time.time()
P = {p.name: p for p in catalog()}
M_EVAL = 4
targets = [("part", [P["pair_7_19"]]), ("part", [P["inner_7_97_17"]]), ("part", [P["triple_17_19_97"]]),
           ("part", [P["quad_17_19_97_193"]]),
           ("construct", [P["pair_7_19"], P["inner_7_97_17"]]), ("construct", [P["triple_17_19_97"], P["pair_7_19"]]),
           ("construct", [P["inner_7_97_17"], P["triple_17_19_97"]]),
           ("construct", [P["triple_17_19_97"], P["pair_7_19"], P["quad_17_19_97_193"]])]
C5 = [P[n] for n in ("inner_7_97_17", "triple_17_19_97", "quad_17_19_97_193", "pair_7_19", "inner5_17_19_61_97_181")]
c5_table = {Construct(C5, w).pattern(): w for w in all_writes(4)}
c5_pattern_of = {w: Construct(C5, w).pattern() for w in all_writes(4)}
qasm_dir = RESULTS / "qasm"
qasm_dir.mkdir(exist_ok=True)
rng = np.random.default_rng(35)
rows = []
for kind, ps in targets:
    writes = list(all_writes(len(ps) - 1)) if len(ps) > 1 else [()]
    for w in writes:
        if len(ps) == 1:
            L, ticks, label = ps[0].T, ps[0].ticks, ps[0].name
        else:
            c = Construct(ps, w)
            L, ticks, label = c.L, c.ticks, "+".join(p.name for p in ps) + f" w={''.join(map(str, w))}"
        n = max(1, math.ceil(math.log2(L)))
        marked = [t for t in range(2 ** n) if t % L in ticks]
        a = len(marked) / 2 ** n
        qasm = compile_amplitude_estimation(marked, n, M_EVAL, f"{label}: L={L}, admissible ticks {ticks}")
        sim, gates = simulate_qasm(qasm)
        exact = canonical_distribution(a, 2 ** M_EVAL)
        tv = 0.5 * float(np.abs(sim - exact).sum())
        # E35b: the loop
        shots = rng.choice(2 ** M_EVAL, 10000, p=sim / sim.sum())
        ws = [tuple((gray(int(y)) >> i) & 1 for i in range(4)) for y in shots]
        outs = [o["pattern"] for o in run_stream(C5, ws)]
        obs = {}
        for o in outs:
            obs[o] = obs.get(o, 0) + 1
        exp_counts = {c5_pattern_of[tuple((gray(y) >> i) & 1 for i in range(4))]: 10000 * exact[y] for y in range(16)}
        keys = sorted(exp_counts, key=lambda k: exp_counts[k])
        bins, cur_o, cur_e = [], 0, 0.0
        for k in keys:  # merge small expected bins
            cur_o += obs.get(k, 0)
            cur_e += exp_counts[k]
            if cur_e >= 5:
                bins.append((cur_o, cur_e))
                cur_o, cur_e = 0, 0.0
        if cur_e > 0:
            if bins:
                o_, e_ = bins.pop()
                bins.append((o_ + cur_o, e_ + cur_e))
            else:
                bins.append((cur_o, cur_e))
        stat = sum((o - e) ** 2 / e for o, e in bins)
        dof = max(1, len(bins) - 1)
        pval = float(chi2.sf(stat, dof)) if len(bins) > 1 else 1.0
        row = dict(kind=kind, label=label, L=L, n_data=n, qubits=n + M_EVAL + n - 1, gates=gates, marked=len(marked),
                   a=a, tv=tv, chi2=stat, dof=dof, p=pval, top_outcome=int(np.argmax(sim)))
        rows.append(row)
        if label in ("triple_17_19_97", "pair_7_19+inner_7_97_17 w=0", "pair_7_19+inner_7_97_17 w=1"):
            (qasm_dir / (label.replace("+", "__").replace(" w=", "_w").replace(" ", "") + ".qasm")).write_text(qasm)
        print(f"{label:55s} L={L:4d} qubits={row['qubits']:2d} marked={len(marked):3d} TV={tv:.2e} p={pval:.3f}",
              flush=True)

save("E35_quantum", __file__, dict(m_eval=M_EVAL, circuits=rows,
                                   verdicts={"E35a": all(r["tv"] < 1e-9 for r in rows),
                                             "E35b": all(r["p"] > 1e-3 for r in rows)}), t0)
