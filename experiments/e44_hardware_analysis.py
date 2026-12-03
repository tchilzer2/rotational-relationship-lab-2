"""E44 - Phase 6 Part E: analysis across every real-hardware readout of Phase 6 (E42 and E43). EXPLORATORY: these
questions were asked after the E42 data were seen, so nothing here is a committed prediction (the committed ones are
E42 and E43). Reads the raw records, reapplies readout mitigation by physical qubit, and asks:

  1. noise shape   does one number explain the hardware? Fit m = F*exact + (1-F)*uniform; report F and what is left.
  2. leak -> F     is F readable WITHOUT knowing the answer, from the selection-rule leak (F_leak = 1 - 2*odd)?
  3. dials         three engine-supplied corrections, each scored against the exact spectrum:
                     post-selection on even outcomes (the selection rule; Hit fields),
                     leak-inversion (m - (1-F_leak)u)/F_leak, then clip and renormalise (Hit fields),
                     mirror symmetrisation P(k) <- (P(k)+P(-k))/2 (every real field: |F(k)| = |F(-k)|).
  4. bit ladder    per-qubit marginal errors against the depolarizing expectation (1-F)(1/2 - exact marginal)
  5. readout fault the raw-minus-mitigated odd weight against the 0->1 rate of the qubit that measured the parity bit
  6. fixed points  outcomes whose exact probability is 1/2^n cannot be moved by uniform noise; how far did they move?
  7. moves         D3 vs E45: is each move's error a reproducible fingerprint, and does the moved field's Walsh
                   structure (which sets the compiled rotation angles) track it?
  8. local witness (exact check) the odd weight of a half-turn-invariant field depends only on the untouched top
                   qubit; with --ibm, also the circuit durations and that qubit's T2 (needs an IBM Quantum account)
Writes results/E44_hardware_analysis.json.
"""
import glob
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import e42_hardware as E42  # noqa
from lab.qfields import plane_field, spectrum_exact  # noqa
from lab.record import RESULTS, save  # noqa

tv = E42.tv


def readouts():
    """Every spectral readout: (label, machine, plane, kind, raw probs, mitigated probs, parity qubit, its e0)."""
    out = []

    def add(label, raw, name, P, r0, r1, plane, kind):
        m = E42.mitigate_mapped(P[name], raw, name, r0, r1)
        q = E42.measmap(raw["qasm"][name])[0]
        out.append(dict(label=label, machine=raw["backend"], plane=plane, kind=kind, raw=P[name], mit=m,
                        parity_qubit=q, parity_e0=r0[q]))
    for p in sorted(glob.glob(str(RESULTS / "E42_hw_*.json"))):
        raw = json.loads(Path(p).read_text())
        P = {k: E42.counts_to_probs(v, 4) for k, v in raw["counts"].items() if not k.startswith(("had", "cal_a"))}
        r0, r1 = E42.physical_rates(raw, *E42.flip_rates([P[f"cal_{k}"] for k in range(16)]))
        for k in ("spec_hit", "spec_hit_x", "spec_class", "spec_class_x"):
            add(f"E42 {raw['backend']} {k}", raw, k, P, r0, r1, 17, k.split("_")[1])
    rp = RESULTS / "E43_hw_runs.json"
    for raw in (json.loads(rp.read_text()) if rp.exists() else []):
        nb = 8 if raw["part"] == "D4" else 4
        P = {k: E42.counts_to_probs(v, nb) for k, v in raw["counts"].items() if not k.startswith(("had", "cal_a"))}
        if raw["part"] == "D4":
            y = np.arange(256)
            e0 = [float(P["cal8_0"][((y >> j) & 1) == 1].sum()) for j in range(8)]
            e1 = [float(P["cal8_1"][((y >> j) & 1) == 0].sum()) for j in range(8)]
            r0, r1 = E42.physical_rates(raw, e0, e1, "cal8_0")
            for k in ("p257_hit", "p257_hit_x"):
                add(f"D4 {raw['backend']} {k}", raw, k, P, r0, r1, 257, "hit")
            continue
        r0, r1 = E42.physical_rates(raw, *E42.flip_rates([P[f"cal_{k}"] for k in range(16)]))
        names = [k for k in P if k.startswith(("spec_", "move_"))]
        for k in names:
            add(f"{raw['part']} {raw['backend']} {k}", raw, k, P, r0, r1, 17, "hit" if "hit" in k else "class")
    return out


def clipnorm(q):
    q = np.clip(np.asarray(q, float), 0, None)
    return q / q.sum()


def analyse(r):
    ex = spectrum_exact(plane_field(r["plane"], r["kind"]))
    n = len(ex)
    u = np.ones(n) / n
    m = np.asarray(r["mit"], float)
    F = float(np.dot(m - u, ex - u) / np.dot(ex - u, ex - u))
    resid = tv(m, F * ex + (1 - F) * u)
    a = dict(label=r["label"], machine=r["machine"], plane=r["plane"], kind=r["kind"], tv=tv(m, ex), F_fit=F,
             residual_after_fit=resid, tv_raw=tv(r["raw"], ex))
    mirror = clipnorm((m + np.roll(m[::-1], 1)) / 2)
    a["tv_mirror"] = tv(mirror, ex)
    if r["kind"] == "hit":
        odd = float(m[1::2].sum())
        Fl = max(1e-9, 1 - 2 * odd)
        a.update(odd=odd, F_leak=Fl, raw_odd=float(np.asarray(r["raw"])[1::2].sum()), parity_qubit=r["parity_qubit"],
                 parity_e0=r["parity_e0"])
        ps = m.copy()
        ps[1::2] = 0
        a["tv_postselect"] = tv(clipnorm(ps), ex)
        inv = (m - (1 - Fl) * u) / Fl
        inv[1::2] = 0
        a["tv_leak_inversion"] = tv(clipnorm(inv), ex)
    nbits = int(np.log2(n))
    bits = []
    for j in range(nbits):
        sel = ((np.arange(n) >> j) & 1) == 1
        bits.append(dict(bit=j, exact=float(ex[sel].sum()), measured=float(m[sel].sum()),
                         depol_expect=float(ex[sel].sum() + (1 - F) * (0.5 - ex[sel].sum()))))
    a["bits"] = bits
    fixed = np.where(np.abs(ex - 1 / n) < 1e-12)[0]
    a["fixed_points"] = dict(k=[int(k) for k in fixed], mean_abs_shift=float(np.mean(np.abs(m[fixed] - ex[fixed])))
                             if len(fixed) else None,
                             mean_abs_shift_other=float(np.mean(np.abs(m - ex)[np.setdiff1d(np.arange(n), fixed)])))
    return a


def local_witness_check():
    from qiskit.circuit.library import QFTGate
    from qiskit.quantum_info import DensityMatrix, Operator, random_density_matrix
    U = Operator(QFTGate(4).inverse())
    plus = DensityMatrix(np.array([[.5, .5], [.5, .5]]))
    worst = max(float(plus.tensor(random_density_matrix(8, seed=s)).evolve(U).probabilities()[1::2].sum())
                for s in range(20))
    deph = {}
    for eps in (0.01, 0.05, 0.2):
        top = DensityMatrix(np.array([[.5, .5 * (1 - 2 * eps)], [.5 * (1 - 2 * eps), .5]]))
        deph[str(eps)] = float(top.tensor(random_density_matrix(8, seed=7)).evolve(U).probabilities()[1::2].sum())
    return dict(max_odd_with_clean_top_and_random_lower_state=worst, odd_when_top_dephased_by_eps=deph)


def moves():
    from scipy.linalg import hadamard
    runs = {r["part"]: r for r in json.loads((RESULTS / "E43_hw_runs.json").read_text()) if r["part"] in ("D3", "E45")}
    if len(runs) < 2:
        return None
    Hd = hadamard(16)
    out = {}
    for kind in ("hit", "class"):
        tvs = {}
        for part, raw in runs.items():
            P = {k: E42.counts_to_probs(v, 4) for k, v in raw["counts"].items()}
            r0, r1 = E42.physical_rates(raw, *E42.flip_rates([P[f"cal_{k}"] for k in range(16)]))
            ex = spectrum_exact(plane_field(17, kind))
            tvs[part] = np.array([tv(E42.mitigate_mapped(P[f"move_{kind}_{o}"], raw, f"move_{kind}_{o}", r0, r1), ex)
                                  for o in range(16)])
        avg = (tvs["D3"] + tvs["E45"]) / 2
        f = plane_field(17, kind)
        w2 = []
        for o in range(16):
            w = Hd @ (np.pi * (np.roll(f, -o) < 0)) / 16
            w2.append(float(sum(abs(w[S]) for S in range(16) if bin(S).count("1") >= 2)))
        g = np.arange(16) % 4 == 3
        out[kind] = dict(tv_D3=tvs["D3"].tolist(), tv_E45=tvs["E45"].tolist(),
                         fingerprint_corr=float(np.corrcoef(tvs["D3"], tvs["E45"])[0, 1]),
                         walsh_weight_2plus=w2, corr_error_vs_walsh_weight=float(np.corrcoef(w2, avg)[0, 1]),
                         mean_3mod4=float(avg[g].mean()), mean_other=float(avg[~g].mean()))
    return out


def durations():
    """Circuit duration and parity-qubit T2 for each Hit readout (needs an IBM Quantum account: --ibm)."""
    import math
    from qiskit import qasm2
    from qiskit_ibm_runtime import QiskitRuntimeService
    svc, B, rows = QiskitRuntimeService(), {}, []
    recs = [json.loads(Path(p).read_text()) for p in sorted(glob.glob(str(RESULTS / "E42_hw_*.json")))]
    recs += json.loads((RESULTS / "E43_hw_runs.json").read_text())
    for r in recs:
        b = B.setdefault(r["backend"], svc.backend(r["backend"]))
        for name in r["qasm"]:
            if not (name.startswith("spec_hit") or name.startswith("p257_hit")):
                continue
            qc = qasm2.loads(r["qasm"][name], custom_instructions=qasm2.LEGACY_CUSTOM_INSTRUCTIONS)
            q = E42.measmap(r["qasm"][name])[0]
            t2 = r["calibration"]["t2_us"].get(str(q)) or b.qubit_properties(q).t2 * 1e6
            d = qc.estimate_duration(b.target)
            rows.append(dict(label=f"{r.get('part', 'E42')} {r['backend']} {name}", duration_us=d * 1e6,
                             parity_qubit=q, t2_us=t2, idle_dephasing=(1 - math.exp(-d * 1e6 / t2)) / 2))
    return rows


if __name__ == "__main__":
    t0 = time.time()
    A = [analyse(r) for r in readouts()]
    hit = [a for a in A if a["kind"] == "hit"]
    corr = lambda x, y: float(np.corrcoef(x, y)[0, 1]) if len(x) > 2 else None
    summary = dict(
        n_readouts=len(A),
        median_residual_after_one_number_fit=float(np.median([a["residual_after_fit"] for a in A])),
        median_tv=float(np.median([a["tv"] for a in A])),
        leak_vs_fit=dict(corr=corr([a["F_leak"] for a in hit], [a["F_fit"] for a in hit]),
                         median_abs_gap=float(np.median([abs(a["F_leak"] - a["F_fit"]) for a in hit]))),
        dials={d: dict(improved=sum(a[d] < a["tv"] for a in (hit if d != "tv_mirror" else A)),
                       of=len(hit if d != "tv_mirror" else A),
                       median_tv_before=float(np.median([a["tv"] for a in (hit if d != "tv_mirror" else A)])),
                       median_tv_after=float(np.median([a[d] for a in (hit if d != "tv_mirror" else A)])))
               for d in ("tv_postselect", "tv_leak_inversion", "tv_mirror")},
        readout_fault=[dict(label=a["label"], raw_minus_mitigated_odd=a["raw_odd"] - a["odd"], parity_qubit=a[
            "parity_qubit"], parity_e0=a["parity_e0"]) for a in hit],
        fixed_points=[dict(label=a["label"], **a["fixed_points"]) for a in A if a["fixed_points"]["k"]])
    summary["local_witness"] = local_witness_check()
    summary["moves"] = moves()
    fx = [a["fixed_points"] for a in A if a["fixed_points"]["k"] and a["plane"] == 17 and a["kind"] == "hit"]
    summary["fixed_point_shift"] = dict(fixed=float(np.mean([x["mean_abs_shift"] for x in fx])),
                                        other=float(np.mean([x["mean_abs_shift_other"] for x in fx])))
    if "--ibm" in sys.argv:
        dur = durations()
        odd = {a["label"].replace("E42 ", "E42 "): a["odd"] for a in hit}
        for d in dur:
            d["odd_mitigated"] = odd.get(d["label"])
        summary["durations"] = dur
    elif (RESULTS / "E44_hardware_analysis.json").exists():  # keep the durations measured by an earlier --ibm run
        old = json.loads((RESULTS / "E44_hardware_analysis.json").read_text()).get("summary", {}).get("durations")
        if old:
            summary["durations"] = old
    for k, v in summary.items():
        if k not in ("readout_fault", "fixed_points", "durations", "moves"):
            print(k, v)
    save("E44_hardware_analysis", __file__, dict(summary=summary, readouts=A), t0)
