"""E42 - Phase 6 Part C: the plane-17 field circuits on real IBM quantum hardware. Predictions: PREDICTIONS_PHASE6.md,
Part C (committed before any job was submitted).

Circuits (4-qubit tick register; tick bit j = qubit j; Qiskit's little-endian order is the lab's order):
  spec_hit, spec_hit_x, spec_class, spec_class_x  H^4, the field as a diagonal phase gate, [X on the top qubit = the
                                                  Auxiliary Control], inverse QFT, measure the 4 tick qubits;
  had_hit, had_class                              Hadamard test of the Auxiliary Control (ancilla = qubit 4);
  cal_0 ... cal_15                                readout calibration: each 4-bit basis state on the same physical
                                                  qubits (tensored per-bit flip rates; borrowed method), and cal_a0 /
                                                  cal_a1 for the ancilla.
Every circuit uses one fixed physical layout (chosen once by the transpiler for spec_hit), so all calibrations apply.
Usage:
  python experiments/e42_hardware.py plan <backend>          compile, print gate counts; submits nothing
  python experiments/e42_hardware.py run <backend> [shots]   submit one Sampler job, wait, save raw results
  python experiments/e42_hardware.py score                   score every saved run against the predictions
Results: results/E42_hw_<backend>_<job id>.json (raw counts, job id, layout, calibration snapshot), results/E42_hardware.json.
"""
import json
import math
import re
import sys
import time
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit, qasm2, transpile
from qiskit.circuit.library import DiagonalGate, QFTGate

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab.qfields import plane_field, spectrum_exact  # noqa
from lab.record import RESULTS, save  # noqa

N = 4


def spectral(f, xtop=False):
    qc = QuantumCircuit(N, N)
    qc.h(range(N))
    qc.append(DiagonalGate([complex(x) for x in f]), range(N))
    if xtop:
        qc.x(N - 1)
    qc.append(QFTGate(N).inverse(), range(N))
    qc.measure(range(N), range(N))
    return qc


def hadamard(f):
    qc = QuantumCircuit(N + 1, 1)
    qc.h(range(N))
    qc.append(DiagonalGate([complex(x) for x in f]), range(N))
    qc.h(N)
    qc.cx(N, N - 1)
    qc.h(N)
    qc.measure(N, 0)
    return qc


def basis(k, n_meas=N, qubits=None):
    qubits = qubits or list(range(n_meas))
    qc = QuantumCircuit(N + 1, n_meas)
    for j, q in enumerate(qubits):
        if (k >> j) & 1:
            qc.x(q)
    qc.measure(qubits, range(n_meas))
    return qc


def circuits():
    hit, cls = plane_field(17, "hit"), plane_field(17, "class")
    c = {"spec_hit": spectral(hit), "spec_hit_x": spectral(hit, True), "spec_class": spectral(cls),
         "spec_class_x": spectral(cls, True), "had_hit": hadamard(hit), "had_class": hadamard(cls)}
    for k in range(16):
        c[f"cal_{k}"] = basis(k)
    c["cal_a0"], c["cal_a1"] = basis(0, 1, [N]), basis(1, 1, [N])
    return c


def compile_all(backend):
    cs = circuits()
    best = None
    for seed in range(12):  # choose the layout from the main circuit
        t = transpile(cs["spec_hit"], backend, optimization_level=3, seed_transpiler=seed)
        n2 = t.count_ops().get("cz", 0)
        if best is None or n2 < best[0]:
            best = (n2, seed, t)
    lay = best[2].layout.initial_index_layout(filter_ancillas=True)
    # the ancilla: a physical neighbour of the top tick qubit not already used
    cmap = backend.coupling_map
    anc = next(q for q in cmap.neighbors(lay[N - 1]) if q not in lay[:N])
    phys = lay[:N] + [anc]
    out = {}
    for name, qc in cs.items():
        q5 = qc if qc.num_qubits == N + 1 else QuantumCircuit(N + 1, qc.num_clbits).compose(qc)
        out[name] = transpile(q5, backend, optimization_level=3, initial_layout=phys, seed_transpiler=best[1])
    return out, phys


def snapshot(backend, phys):
    t = backend.target
    pairs = [(a, b) for a in phys for b in phys if (a, b) in t["cz"]]
    return dict(backend=backend.name, physical_qubits=phys,
                readout_error={q: t["measure"][(q,)].error for q in phys},
                sx_error={q: t["sx"][(q,)].error for q in phys},
                cz_error={f"{a}-{b}": t["cz"][(a, b)].error for a, b in pairs},
                t1_us={q: backend.qubit_properties(q).t1 * 1e6 for q in phys},
                t2_us={q: backend.qubit_properties(q).t2 * 1e6 for q in phys})


def counts_to_probs(counts, nbits):
    p = np.zeros(2 ** nbits)
    for k, v in counts.items():
        p[int(k, 2)] += v
    return p / p.sum()


def flip_rates(cal):
    """Per-bit e0 (0->1) and e1 (1->0) from the 16 basis-state calibration histograms."""
    e0, e1 = [], []
    for j in range(N):
        a = [cal[k][[y for y in range(16) if (y >> j) & 1]].sum() for k in range(16) if not (k >> j) & 1]
        b = [cal[k][[y for y in range(16) if not (y >> j) & 1]].sum() for k in range(16) if (k >> j) & 1]
        e0.append(float(np.mean(a)))
        e1.append(float(np.mean(b)))
    return e0, e1


def mitigate(p, e0, e1):
    n = int(round(math.log2(len(p))))
    t = np.asarray(p, float).reshape((2,) * n)
    for j in range(n):
        Minv = np.linalg.inv(np.array([[1 - e0[j], e1[j]], [e0[j], 1 - e1[j]]]))
        t = np.moveaxis(np.tensordot(Minv, t, axes=([1], [n - 1 - j])), 0, n - 1 - j)
    return t.reshape(-1)


def measmap(qasm):
    """Classical bit -> physical qubit it was measured on, read from the compiled QASM. The compiler's routing can end
    a logical bit on a different physical qubit than the calibration circuits measured it on, so the readout rates must
    follow the physical qubit (the first scoring of E42, before v1.3.1, used the bit index; see RESULTS_PHASE6.md)."""
    return {int(c): int(q) for q, c in re.findall(r"measure q\[(\d+)\] -> c\[(\d+)\]", qasm)}


def physical_rates(raw, e0, e1, cal_name="cal_0"):
    cm = measmap(raw["qasm"][cal_name])
    return {cm[j]: e0[j] for j in range(len(e0))}, {cm[j]: e1[j] for j in range(len(e1))}


def mitigate_mapped(p, raw, name, r0, r1):
    mm = measmap(raw["qasm"][name])
    n = len(mm)
    return mitigate(p, [r0[mm[j]] for j in range(n)], [r1[mm[j]] for j in range(n)])


tv = lambda a, b: 0.5 * float(np.abs(np.asarray(a) - np.asarray(b)).sum())


def score_run(raw):
    P = {k: counts_to_probs(v, 1 if k.startswith(("had", "cal_a")) else N) for k, v in raw["counts"].items()}
    cal = [P[f"cal_{k}"] for k in range(16)]
    e0, e1 = flip_rates(cal)
    a0, a1 = float(P["cal_a0"][1]), float(P["cal_a1"][0])
    r0, r1 = physical_rates(raw, e0, e1)
    M = {k: mitigate_mapped(P[k], raw, k, r0, r1) for k in ("spec_hit", "spec_hit_x", "spec_class", "spec_class_x")}
    first = {k: mitigate(P[k], e0, e1) for k in ("spec_hit", "spec_class")}  # as first scored (bit-index rates)
    ex = {"hit": spectrum_exact(plane_field(17, "hit")), "class": spectrum_exact(plane_field(17, "class"))}
    had = {k: (P[k][0] - a1) / (1 - a0 - a1) for k in ("had_hit", "had_class")}  # readout-corrected P(ancilla 0)
    h = M["spec_hit"]
    r = dict(backend=raw["backend"], job_id=raw["job_id"], flip_e0=e0, flip_e1=e1, anc_e0=a0, anc_e1=a1,
             P8_hit=float(h[8]), P0_hit=float(h[0]), h_estimate=8 * math.sqrt(max(h[8], 0)),
             H_estimate=8 * (1 - math.sqrt(max(h[0], 0))),
             odd_hit=float(h[1::2].sum()), odd_class=float(M["spec_class"][1::2].sum()),
             tv_control_hit=tv(M["spec_hit"], M["spec_hit_x"]), tv_control_class=tv(M["spec_class"], M["spec_class_x"]),
             had_hit=float(had["had_hit"]), had_class=float(had["had_class"]),
             tv_raw={k: tv(P[k], ex[k.split("_")[1]]) for k in M}, tv_mitigated={k: tv(M[k], ex[k.split("_")[1]])
                                                                                    for k in M},
             mitigated={k: [float(x) for x in v] for k, v in M.items()},
             raw_odd_hit=float(P["spec_hit"][1::2].sum()), raw_odd_class=float(P["spec_class"][1::2].sum()),
             flip_by_physical_qubit=dict(e0={str(q): v for q, v in r0.items()}, e1={str(q): v for q, v in r1.items()}),
             parity_bit_qubit={k: measmap(raw["qasm"][k])[0] for k in M},
             first_scoring=dict(odd_hit=float(first["spec_hit"][1::2].sum()),
                                odd_class=float(first["spec_class"][1::2].sum()),
                                h_estimate=8 * math.sqrt(max(first["spec_hit"][8], 0)),
                                tv_hit=tv(first["spec_hit"], ex["hit"])))
    lo, hi = 0.03515625, 0.09765625
    r["verdicts"] = {"E42a": lo <= r["P8_hit"] <= hi and lo <= r["P0_hit"] <= hi,
                     "E42b": r["odd_hit"] <= 0.10 and 0.30 <= r["odd_class"] <= 0.45,
                     "E42c": r["tv_control_hit"] <= 0.05 and r["tv_control_class"] <= 0.05,
                     "E42d": r["had_hit"] >= 0.90 and 0.55 <= r["had_class"] <= 0.70
                     and r["had_hit"] - r["had_class"] >= 0.25}
    return r


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd in ("plan", "run"):
        from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2
        service = QiskitRuntimeService()
        backend = service.backend(sys.argv[2])
        comp, phys = compile_all(backend)
        for k in ("spec_hit", "spec_hit_x", "spec_class", "spec_class_x", "had_hit", "had_class"):
            ops = comp[k].count_ops()
            print(f"{k:13s} cz={ops.get('cz', 0):3d} depth={comp[k].depth():4d}")
        print("physical qubits", phys, "| circuits", len(comp))
        if cmd == "run":
            shots = int(sys.argv[3]) if len(sys.argv) > 3 else 8192
            names = list(comp)
            snap = snapshot(backend, phys)
            job = SamplerV2(mode=backend).run([comp[k] for k in names], shots=shots)
            print("submitted job", job.job_id(), flush=True)
            res = job.result()
            counts = {k: res[i].data[list(res[i].data.keys())[0]].get_counts() for i, k in enumerate(names)}
            usage = None
            try:
                usage = job.usage()
            except Exception:
                pass
            raw = dict(backend=backend.name, job_id=job.job_id(), shots=shots, submitted_utc=time.strftime(
                "%Y-%m-%dT%H:%M:%SZ", time.gmtime()), usage_seconds=usage, calibration=snap, counts=counts,
                qasm={k: qasm2.dumps(comp[k]) for k in names})
            out = RESULTS / f"E42_hw_{backend.name}_{job.job_id()}.json"
            out.write_text(json.dumps(raw, indent=1))
            print("saved", out.name, "usage seconds", usage)
    elif cmd == "score":
        t0 = time.time()
        runs = [score_run(json.loads(p.read_text())) for p in sorted(RESULTS.glob("E42_hw_*.json"))]
        for r in runs:
            print(r["backend"], {k: round(v, 4) for k, v in r.items() if isinstance(v, float)}, r["verdicts"])
        allv = {k: all(r["verdicts"][k] for r in runs) for k in ("E42a", "E42b", "E42c", "E42d")}
        save("E42_hardware", __file__, dict(runs=runs, verdicts=dict(allv, E42e="exploratory")), t0)
