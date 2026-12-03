"""E43 - Phase 6 Part D: more real-hardware runs (predictions: PREDICTIONS_PHASE6.md, Part D, committed before any
Part D job). Reuses the E42 circuits and scoring (experiments/e42_hardware.py).

  D1 ibm_marrakesh              the 24 E42 circuits again on the E42 layout (reproducibility, and the qubit-39 readout
                                fault behind the first-scoring error)
  D2 ibm_fez                    the 24 E42 circuits on a third machine, on a path of qubits that all have T2 >= 100 us
                                and listed readout error <= 0.02 (lowest listed error among such paths, fewest CZ)
  D3 ibm_kingston               write averaging: the 16 whole-field moves f(t + o) of the plane-17 Hit and class fields
                                (4,096 shots each; identical exact spectra, different compiled circuits) against the
                                unmoved circuit at 65,536 shots; 16 basis-state calibrations
  D4 ibm_kingston               plane 257 on 8 qubits (Hit field, with and without the Auxiliary Control; ~300 CZ),
                                calibrated by the all-0 and all-1 basis states, on the fewest-CZ layout
Readout mitigation follows the physical qubit each bit was measured on (E42.mitigate_mapped).
All raw results of Part D go into one file, results/E43_hw_runs.json (raw counts, job ids, layouts, compiled QASM,
run-time calibration). Usage:
  python experiments/e43_hardware.py plan             compile everything, print gate counts and layouts
  python experiments/e43_hardware.py run D1|D2|D3|D4  submit one job, wait, append to results/E43_hw_runs.json
  python experiments/e43_hardware.py score            score Part D (and the post-selection test on E42 + Part D)
"""
import glob
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit, qasm2, transpile
from qiskit.circuit.library import DiagonalGate, QFTGate

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import e42_hardware as E42  # noqa
from lab.qfields import plane_field, spectrum_exact  # noqa
from lab.record import RESULTS, save  # noqa

RAW = RESULTS / "E43_hw_runs.json"
JOBS = {"D1": "ibm_marrakesh", "D2": "ibm_fez", "D2r": "ibm_fez", "D3": "ibm_kingston", "D4": "ibm_kingston",
        "E45": "ibm_kingston"}
LIMITS = {"t2_us": 100, "readout": 0.02}
EXCLUDE = set()  # physical qubits excluded from layouts (D2r: ibm_fez 123, stuck reading 1 in D2)
tv = E42.tv


def qubit_ok(backend, q):
    t, qp = backend.target, backend.qubit_properties(q)
    m = t["measure"].get((q,))
    return q not in EXCLUDE and (qp is not None and qp.t2 is not None and qp.t2 * 1e6 >= LIMITS["t2_us"] and m is not None
            and m.error is not None and m.error <= LIMITS["readout"])


def pad(qc, n):
    return qc if qc.num_qubits == n else QuantumCircuit(n, qc.num_clbits).compose(qc)


def good_paths(backend, n, keep=6):
    """Simple paths of n physical qubits whose qubits all pass qubit_ok, ranked by listed readout + CZ error."""
    t, cmap = backend.target, backend.coupling_map
    ok = {q for q in range(backend.num_qubits) if qubit_ok(backend, q)}
    err = lambda path: sum(t["measure"][(q,)].error for q in path) + sum(
        (t["cz"][(a, b)] if (a, b) in t["cz"] else t["cz"][(b, a)]).error or 1 for a, b in zip(path, path[1:]))
    paths = []

    def dfs(path):
        if len(path) == n:
            paths.append(list(path))
            return
        for q in cmap.neighbors(path[-1]):
            if q in ok and q not in path and ((path[-1], q) in t["cz"] or (q, path[-1]) in t["cz"]):
                dfs(path + [q])
    for q in ok:
        dfs([q])
    paths.sort(key=err)
    return paths[:keep]


def compile_on(backend, circs, phys, main, seeds=6):
    n = len(phys)
    best = min(range(seeds), key=lambda s: transpile(pad(circs[main], n), backend, optimization_level=3,
                                                     initial_layout=phys, seed_transpiler=s).count_ops().get("cz", 0))
    return {k: transpile(pad(qc, n), backend, optimization_level=3, initial_layout=phys, seed_transpiler=best)
            for k, qc in circs.items()}


def best_path_compile(backend, circs, n, main):
    cands = []
    for path in good_paths(backend, n):
        comp = compile_on(backend, circs, path, main, seeds=3)
        cands.append((comp[main].count_ops().get("cz", 0), path, comp))
    cands.sort(key=lambda c: c[0])
    return cands[0][2], cands[0][1]


def moves_circuits():
    c = {}
    for kind in ("hit", "class"):
        f = plane_field(17, kind)
        for o in range(16):
            c[f"move_{kind}_{o}"] = E42.spectral(np.roll(f, -o))
    for k in range(16):
        c[f"cal_{k}"] = E42.basis(k)
    return c


def p257_circuits():
    f = plane_field(257, "hit")
    g = f[:128]
    assert (f[128:] == g).all()  # half-turn invariance (E37d): the field ignores the top qubit
    c = {}
    for x in (False, True):
        qc = QuantumCircuit(8, 8)
        qc.h(range(8))
        qc.append(DiagonalGate([complex(v) for v in g]), range(7))
        if x:
            qc.x(7)
        qc.append(QFTGate(8).inverse(), range(8))
        qc.measure(range(8), range(8))
        c["p257_hit_x" if x else "p257_hit"] = qc
    for b in (0, 1):
        qc = QuantumCircuit(8, 8)
        if b:
            qc.x(range(8))
        qc.measure(range(8), range(8))
        c[f"cal8_{b}"] = qc
    return c


E42_LAYOUT_MARRAKESH = [53, 54, 52, 39, 33]


def build(job, backend):
    if job == "D1":
        comp, phys = compile_on(backend, E42.circuits(), E42_LAYOUT_MARRAKESH, "spec_hit", seeds=12), E42_LAYOUT_MARRAKESH
        shots = {k: 8192 for k in comp}
    elif job in ("D2", "D2r"):
        if job == "D2r":  # no strict-limit path avoids qubit 123, so the limits are relaxed slightly
            EXCLUDE.add(123)
            LIMITS.update(t2_us=80, readout=0.03)
        comp, phys = best_path_compile(backend, E42.circuits(), 5, "spec_hit")
        shots = {k: 8192 for k in comp}
    elif job == "E45":  # replication of the D3 moves only, on the D3 layout
        phys = [57, 67, 68, 69, 70]
        comp = compile_on(backend, moves_circuits(), phys, "move_hit_0", seeds=3)
        shots = {k: 4096 for k in comp}
    elif job == "D3":
        # the runtime needs one shot count per job: the single circuit at 65,536 shots is run as 16 copies of the same
        # compiled circuit at 4,096 shots each and pooled (statistically the same)
        comp, phys = best_path_compile(backend, moves_circuits(), 5, "move_hit_0")
        for kind in ("hit", "class"):
            for i in range(16):
                comp[f"single_{kind}_{i}"] = comp[f"move_{kind}_0"]
        shots = {k: 4096 for k in comp}
    else:  # fewest CZ wins here: a strict-quality path needs ~528 CZ against ~298 for the transpiler's own layout
        circs = p257_circuits()
        t = min((transpile(circs["p257_hit"], backend, optimization_level=3, seed_transpiler=sd) for sd in range(8)),
                key=lambda c: c.count_ops().get("cz", 0))
        phys = t.layout.initial_index_layout(filter_ancillas=True)[:8]
        comp = compile_on(backend, circs, phys, "p257_hit", seeds=4)
        shots = {k: 8192 for k in comp}
    return comp, phys, all(qubit_ok(backend, q) for q in phys), shots


def run(job):
    from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2
    backend = QiskitRuntimeService().backend(JOBS[job])
    comp, phys, ok, shots = build(job, backend)
    names = list(comp)
    snap = E42.snapshot(backend, phys)
    sampler = SamplerV2(mode=backend)
    j = sampler.run([(comp[k], None, shots[k]) for k in names])
    print(job, backend.name, "submitted", j.job_id(), "layout", phys, "quality layout" if ok else "best available",
          flush=True)
    res = j.result()
    counts = {k: res[i].data[list(res[i].data.keys())[0]].get_counts() for i, k in enumerate(names)}
    try:
        usage = j.usage()
    except Exception:
        usage = None
    runs = json.loads(RAW.read_text()) if RAW.exists() else []
    runs.append(dict(part=job, backend=backend.name, job_id=j.job_id(), quality_layout=ok, shots=shots,
                     submitted_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), usage_seconds=usage,
                     calibration=snap, counts=counts, qasm={k: qasm2.dumps(comp[k]) for k in names}))
    RAW.write_text(json.dumps(runs, indent=1))
    print("saved", job, "usage seconds", usage, flush=True)


def postselect_even(p):
    q = np.array(p, float).copy()
    q[1::2] = 0
    q = np.clip(q, 0, None)
    return q / q.sum()


def score():
    t0 = time.time()
    runs = json.loads(RAW.read_text())
    out = {"D1_D2": [], "D3": None, "D4": None}
    hit_readouts = []  # (label, mitigated distribution, exact) for the post-selection test
    for p in sorted(glob.glob(str(RESULTS / "E42_hw_*.json"))):
        r = E42.score_run(json.loads(Path(p).read_text()))
        for k in ("spec_hit", "spec_hit_x"):
            hit_readouts.append((f"E42 {r['backend']} {k}", r["mitigated"][k], spectrum_exact(plane_field(17, "hit"))))
    for run_ in runs:
        if run_["part"] in ("D1", "D2", "D2r"):
            r = E42.score_run(run_)
            r["part"], r["quality_layout"] = run_["part"], run_["quality_layout"]
            out["D1_D2"].append(r)
            for k in ("spec_hit", "spec_hit_x"):
                hit_readouts.append((f"{run_['part']} {r['backend']} {k}", r["mitigated"][k],
                                     spectrum_exact(plane_field(17, "hit"))))
        elif run_["part"] == "D3":
            P = {k: E42.counts_to_probs(v, 4) for k, v in run_["counts"].items()}
            e0, e1 = E42.flip_rates([P[f"cal_{k}"] for k in range(16)])
            r0, r1 = E42.physical_rates(run_, e0, e1)
            mit = lambda k: E42.mitigate_mapped(P[k], run_, k, r0, r1)
            d3 = {}
            for kind in ("hit", "class"):
                ex = spectrum_exact(plane_field(17, kind))
                mv = [mit(f"move_{kind}_{o}") for o in range(16)]
                avg = np.mean(mv, axis=0)
                single = E42.mitigate_mapped(np.mean([P[f"single_{kind}_{i}"] for i in range(16)], axis=0), run_,
                                             f"single_{kind}_0", r0, r1)
                d3[kind] = dict(tv_each_move=[tv(m, ex) for m in mv], tv_average=tv(avg, ex), tv_single_65536=tv(
                    single, ex), max_tv_between_moves=max(tv(a, b) for a in mv for b in mv))
                if kind == "hit":
                    for o, m in enumerate(mv):
                        hit_readouts.append((f"D3 move {o}", m, ex))
                    hit_readouts.append(("D3 single", single, ex))
            out["D3"] = d3
        elif run_["part"] == "D4":
            c = run_["counts"]
            P = {k: E42.counts_to_probs(v, 8) for k, v in c.items()}
            y = np.arange(256)
            e0 = [float(P["cal8_0"][((y >> j) & 1) == 1].sum()) for j in range(8)]
            e1 = [float(P["cal8_1"][((y >> j) & 1) == 0].sum()) for j in range(8)]
            r0, r1 = E42.physical_rates(run_, e0, e1, "cal8_0")
            ex = spectrum_exact(plane_field(257, "hit"))
            M = {k: E42.mitigate_mapped(P[k], run_, k, r0, r1) for k in ("p257_hit", "p257_hit_x")}
            m = M["p257_hit"]
            odd_raw = float(P["p257_hit"][1::2].sum())
            F = max(0.0, 1 - 2 * float(m[1::2].sum()))  # fidelity estimate from the selection-rule leak
            out["D4"] = dict(P0=float(m[0]), P0_exact=float(ex[0]), P0_from_leak=F * float(ex[0]) + (1 - F) / 256,
                             P128=float(m[128]), P128_exact=float(ex[128]), h_estimate=128 * math.sqrt(max(m[128], 0)),
                             odd=float(m[1::2].sum()), odd_raw=odd_raw, F_from_leak=F, tv=tv(m, ex),
                             tv_postselected=tv(postselect_even(m), ex), tv_control=tv(M["p257_hit"], M["p257_hit_x"]),
                             flip_e0=e0, flip_e1=e1, mitigated=[float(v) for v in m])
            hit_readouts.append(("D4 plane 257", m, ex))
    v = {}
    e45 = [r_ for r_ in runs if r_["part"] in ("D3", "E45")]
    out["move_pattern"] = {}
    rng = np.random.default_rng(0)
    for run_ in e45:
        P = {k: E42.counts_to_probs(v, 4) for k, v in run_["counts"].items()}
        r0, r1 = E42.physical_rates(run_, *E42.flip_rates([P[f"cal_{k}"] for k in range(16)]))
        res = {}
        x_all = np.zeros(16)
        for kind in ("hit", "class"):
            ex = spectrum_exact(plane_field(17, kind))
            M = np.array([E42.mitigate_mapped(P[f"move_{kind}_{o}"], run_, f"move_{kind}_{o}", r0, r1) for o in range(16)])
            x = np.array([tv(m, ex) for m in M])
            x_all += x
            dist = np.array([tv(m, M.mean(0)) for m in M])
            g = np.arange(16) % 4 == 3
            res[kind] = dict(tv_moves=x.tolist(), mean_3mod4=float(x[g].mean()), mean_other=float(x[~g].mean()),
                             consensus_corr=float(np.corrcoef(dist, x)[0, 1]), tv_average=tv(M.mean(0), ex))
        g = np.arange(16) % 4 == 3
        d0 = x_all[g].mean() - x_all[~g].mean()
        res["combined_perm_p"] = float(np.mean([(lambda gg: x_all[gg].mean() - x_all[~gg].mean())(rng.permutation(g))
                                                >= d0 for _ in range(20000)]))
        out["move_pattern"][run_["part"]] = res
    if "E45" in out["move_pattern"]:
        e = out["move_pattern"]["E45"]
        v["E45a"] = e["combined_perm_p"] < 0.05 and all(e[k]["mean_3mod4"] > e[k]["mean_other"] for k in ("hit", "class"))
        v["E45b"] = all(e[k]["consensus_corr"] > 0.3 for k in ("hit", "class"))
    ps = [dict(label=l, tv=tv(m, ex), tv_postselected=tv(postselect_even(m), ex)) for l, m, ex in hit_readouts]
    out["postselection"] = ps
    for r in out["D1_D2"]:
        v[r["part"]] = all(r["verdicts"].values())
    if out["D3"]:
        v["D3a"] = all(t <= 0.08 for kind in ("hit", "class") for t in out["D3"][kind]["tv_each_move"])
        v["D3b"] = all(out["D3"][k]["tv_average"] < out["D3"][k]["tv_single_65536"] for k in ("hit", "class"))
    if out["D4"]:
        d = out["D4"]
        v["D4a"] = abs(d["P0"] - d["P0_from_leak"]) <= 0.03
        v["D4b"] = d["tv_control"] <= 0.10
    v["PS"] = all(x["tv_postselected"] < x["tv"] for x in ps)
    for k, val in v.items():
        print(k, val)
    save("E43_hardware", __file__, dict(results=out, verdicts=v), t0)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "plan":
        from qiskit_ibm_runtime import QiskitRuntimeService
        svc = QiskitRuntimeService()
        for job in ("D1", "D2", "D3", "D4"):
            b = svc.backend(JOBS[job])
            comp, phys, ok, shots = build(job, b)
            mx = max(c.count_ops().get("cz", 0) for c in comp.values())
            print(job, b.name, "layout", phys, "quality" if ok else "best available", "| circuits", len(comp),
                  "| max CZ", mx, "| shots", sum(shots.values()), flush=True)
    elif cmd == "run":
        run(sys.argv[2])
    elif cmd == "score":
        score()
