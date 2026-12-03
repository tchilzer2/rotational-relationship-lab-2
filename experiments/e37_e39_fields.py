"""E37-E39 - fields of the Chilzer State Engine on a qubit register (Phase 6 Part A). Predictions: PREDICTIONS_PHASE6.md.

p = 17 and 257: circuits compiled to OpenQASM 2.0 and executed gate by gate (lab/qfields.run_ops).
p = 65537: the field as an exact diagonal and the QFT as an exact FFT on 16 qubits (labelled "exact" in the record).
Usage: python experiments/e37_e39_fields.py
"""
import math
import random
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab.qfields import (FERMAT, distribution, hadamard_test_qasm, plane_field, product_field, run_ops,  # noqa
                         spectral_qasm, spectrum_exact)
from lab.record import RESULTS, save  # noqa

t0 = time.time()
H_FORMS = {17: 2, 257: 6, 65537: 138}  # h(-3p) by reduced binary quadratic forms (committed in the predictions)
CIRCUIT = (17, 257)
qasm_dir = RESULTS / "qasm"
qasm_dir.mkdir(exist_ok=True)
tv = lambda a, b: 0.5 * float(np.abs(np.asarray(a) - np.asarray(b)).sum())
log = lambda *a: print(f"[{time.time() - t0:7.1f}s]", *a, flush=True)


def measured(f, label, keep=False, pre_x_top=False):
    """Spectral readout: gate by gate for 4- and 8-qubit registers, exact for 16."""
    if len(f) > 256:
        g = np.roll(f, -len(f) // 2) if pre_x_top else f
        return spectrum_exact(g), "exact"
    q = spectral_qasm(f, label, pre_x_top)
    if keep:
        (qasm_dir / f"{label}.qasm").write_text(q)
    return distribution(q)[0], "circuit"


def amplitudes(f, pre_x_top=False):
    """Tick-register amplitudes after the inverse QFT (ancillas 0)."""
    n = int(math.log2(len(f)))
    if n > 8:
        g = np.roll(f, -len(f) // 2) if pre_x_top else f
        return np.fft.fft(g) / len(g)
    psi = run_ops(spectral_qasm(f, "amp", pre_x_top))[0]
    return psi[: 2 ** n]


# ---------------------------------------------------------------- E37
e37 = {}
for p, n in FERMAT.items():
    m = 2 ** n
    f = plane_field(p, "hit")
    P, how = measured(f, f"E37_hit_p{p}", keep=(p == 17))
    exact = spectrum_exact(f)
    H = int((f < 0).sum())
    pred_mid, pred_zero = (2 * H_FORMS[p] / m) ** 2, (1 - 2 * H / m) ** 2
    odd_max = float(P[1::2].max())
    # selection rule at every dial: circuits for all dials of 17 and 257, exact for 200 seeded dials of 65537
    dials = range(m) if p in CIRCUIT else random.Random(37).sample(range(m), 200)
    odd_all = 0.0
    for d in dials:
        Pd, _ = measured(np.roll(f, -d), "dial")
        odd_all = max(odd_all, float(Pd[1::2].max()))
    g = plane_field(p, "class")
    Pc, _ = measured(g, f"E37_class_p{p}")
    e37[p] = dict(m=m, how=how, hits=H, H_pred=(m + 2) // 3, tv_vs_exact=tv(P, exact), P_mid=float(P[m // 2]),
                  P_mid_pred=pred_mid, P_zero=float(P[0]), P_zero_pred=pred_zero, odd_max_dial0=odd_max,
                  odd_max_all_dials=odd_all, dials_checked=len(dials),
                  open_lines=dict(hit_P_quarter=float(P[m // 4]), hit_P_eighth=float(P[m // 8]),
                                  hit_P_3eighths=float(P[3 * m // 8]), class_P_mid=float(Pc[m // 2]),
                                  class_P_quarter=float(Pc[m // 4]), class_P_zero=float(Pc[0]),
                                  class_odd_total=float(Pc[1::2].sum())))
    log("E37", p, {k: v for k, v in e37[p].items() if k != "open_lines"})

# ---------------------------------------------------------------- E38
e38 = dict(whole_moves={}, conv={}, shaping={})
# (a) whole-field moves: single planes (every offset for 17/257; 200 seeded for 65537) and the 17 x 257 product
worst_a = 0.0
for p, n in FERMAT.items():
    for kind in ("hit", "class"):
        f = plane_field(p, kind)
        base = spectrum_exact(f)
        offs = range(len(f)) if p in CIRCUIT else random.Random(38).sample(range(len(f)), 200)
        for o in offs:
            P, _ = measured(np.roll(f, -o), "move")
            worst_a = max(worst_a, float(np.abs(P - base).max()))
for kind in ("hit", "class"):
    base = spectrum_exact(product_field(8, [(17, kind, 0), (257, kind, 0)]))
    for o in range(256):
        P, _ = measured(product_field(8, [(17, kind, o), (257, kind, o)]), "move")
        worst_a = max(worst_a, float(np.abs(P - base).max()))
e38["whole_moves"] = dict(max_abs_change=worst_a)
log("E38a worst change", worst_a)


def conv_spectrum(N, planes):
    """Convolution formula from single-plane spectra: plane i (period m_i | N) at offset o_i contributes
    F_i(j) e^{2 pi i j o_i / m_i} at frequency j N/m_i; the product field's spectrum is the cyclic convolution."""
    F = np.zeros(N, complex)
    F[0] = 1.0
    for p, kind, o in planes:
        fp = plane_field(p, kind, 0)
        mp = len(fp)
        Fi = np.fft.fft(fp) / mp * np.exp(2j * np.pi * np.arange(mp) * o / mp)
        G = np.zeros(N, complex)
        step = N // mp
        nz = np.nonzero(np.abs(F) > 0)[0]
        if len(nz) <= mp:  # sum over the sparser support
            for k0 in nz:
                G[(k0 + step * np.arange(mp)) % N] += F[k0] * Fi
        else:
            for j in np.nonzero(np.abs(Fi) > 0)[0]:
                G += Fi[j] * np.roll(F, step * j)
        F = G
    return np.abs(F) ** 2


worst_b = {}
tables = {}
for kind in ("hit", "class"):
    w, allP = 0.0, np.zeros((16, 256, 256))
    for o1 in range(16):
        for o2 in range(256):
            f = product_field(8, [(17, kind, o1), (257, kind, o2)])
            P, _ = measured(f, "conv")
            allP[o1, o2] = P
            w = max(w, tv(P, conv_spectrum(256, [(17, kind, o1), (257, kind, o2)])))
        log("E38b", kind, "o1 =", o1, "worst TV so far", w)
    worst_b[f"17x257_{kind}"] = w
    tables[kind] = allP
rng = random.Random(3838)
for kind in ("hit", "class"):
    w = 0.0
    for _ in range(200):
        o = (rng.randrange(16), rng.randrange(256), rng.randrange(65536))
        f = product_field(16, [(17, kind, o[0]), (257, kind, o[1]), (65537, kind, o[2])])
        w = max(w, tv(spectrum_exact(f), conv_spectrum(65536, [(17, kind, o[0]), (257, kind, o[1]),
                                                                (65537, kind, o[2])])))
    worst_b[f"17x257x65537_{kind}"] = w
    log("E38b 3-plane", kind, w)
e38["conv"] = worst_b
# (c) shaping table from the 4,096 measured spectra of each 17 x 257 product field
for kind, allP in tables.items():
    flat = allP.reshape(4096, 256)
    best = flat.max(0)
    arg = flat.argmax(0)
    base = flat[0]
    top = np.argsort(-best)[:8]
    e38["shaping"][kind] = dict(
        best_per_k=[float(x) for x in best], unwritten_per_k=[float(x) for x in base],
        writes_reaching_best=[int((np.abs(flat[:, k] - best[k]) < 1e-12).sum()) for k in range(256)],
        top_targets=[dict(k=int(k), best=float(best[k]), unwritten=float(base[k]),
                          write=(int(arg[k] // 256), int(arg[k] % 256))) for k in top],
        mean_best=float(best.mean()), max_gain=float((best - base).max()),
        k_max_gain=int((best - base).argmax()), distinct_spectra=int(len({tuple(np.round(r, 12)) for r in flat})))
    log("E38c", kind, e38["shaping"][kind]["top_targets"][:3])

# ---------------------------------------------------------------- E39
e39 = dict(control={}, hadamard={}, adders={})
worst_c, worst_sign = 0.0, 0.0
for p, n in FERMAT.items():
    for kind in ("hit", "class"):
        f = plane_field(p, kind)
        P0, _ = measured(f, "ctl")
        P1, _ = measured(f, "ctl", pre_x_top=True)
        worst_c = max(worst_c, float(np.abs(P0 - P1).max()))
        A0, A1 = amplitudes(f), amplitudes(f, True)
        sgn = (-1.0) ** np.arange(len(f))
        worst_sign = max(worst_sign, float(np.abs(A1 - sgn * A0).max()))
        m = len(f)
        H = int((plane_field(p, "hit") < 0).sum())
        pred = 1.0 if kind == "hit" else (1 + (1 - 2 * H / m)) / 2
        if p in CIRCUIT:
            q = hadamard_test_qasm(f, f"E39 Hadamard test of X_top, {kind} field p={p}")
            if p == 17:
                (qasm_dir / f"E39_hadamard_{kind}_p17.qasm").write_text(q)
            val, how = float(distribution(q)[0][0]), "circuit"
        else:
            val, how = (1 + float(np.mean(f * np.roll(f, -m // 2)))) / 2, "exact"
        e39["hadamard"][f"{p}_{kind}"] = dict(how=how, P_anc0=val, pred=pred, diff=abs(val - pred),
                                              odd_total=float(P0[1::2].sum()),
                                              odd_pred=(0.0 if kind == "hit" else H / m))
e39["control"] = dict(max_prob_change=worst_c, max_amp_vs_signflip=worst_sign)
log("E39a", e39["control"])


def low_diff(psi, s, j):
    """Upper bound on the trace distance between the reduced states of qubits 0..j-1 of psi and s (real states).
    rho = A^T A with A = psi reshaped (2^(n-j), 2^j); ||rho - rho'||_F^2 = ||A A^T||^2 + ||B B^T||^2 - 2 ||A B^T||^2,
    computed on the smaller side; trace distance <= sqrt(rank)/2 * ||.||_F with rank <= 2 min(rows, cols)."""
    if j == 0:
        return 0.0
    A, B = psi.reshape(-1, 2 ** j), s.reshape(-1, 2 ** j)
    r, c = A.shape
    if c <= r:
        fro = float(np.linalg.norm(A.T @ A - B.T @ B))
    else:
        sq = np.linalg.norm(A @ A.T) ** 2 + np.linalg.norm(B @ B.T) ** 2 - 2 * np.linalg.norm(A @ B.T) ** 2
        fro = math.sqrt(max(0.0, float(sq)))
    return 0.5 * math.sqrt(2 * min(r, c)) * fro


worst_low, level_changes = 0.0, {}
for p, n in FERMAT.items():
    m = 2 ** n
    for kind in ("hit", "class"):
        psi = plane_field(p, kind).astype(float) / math.sqrt(m)
        for h in range(1, m):
            j = (h & -h).bit_length() - 1
            s = np.roll(psi, -h)
            worst_low = max(worst_low, low_diff(psi, s, j))
            level_changes.setdefault((p, h), False)
            level_changes[(p, h)] |= low_diff(psi, s, j + 1) > 1e-9
    log("E39c", p, "worst below-level bound", worst_low)
missing = [k for k, v in level_changes.items() if not v]
e39["adders"] = dict(max_change_below_v2=worst_low, writes_checked=len(level_changes),
                     writes_with_no_field_changing_at_v2=len(missing), examples_missing=[list(k) for k in missing[:10]])

v = {"E37a": all(e37[p]["tv_vs_exact"] < 1e-9 for p in e37),
     "E37b": all(abs(e37[p]["P_mid"] - e37[p]["P_mid_pred"]) < 1e-12 for p in e37),
     "E37c": all(abs(e37[p]["P_zero"] - e37[p]["P_zero_pred"]) < 1e-12 and e37[p]["hits"] == e37[p]["H_pred"]
                 for p in e37),
     "E37d": all(e37[p]["odd_max_all_dials"] < 1e-12 for p in e37),
     "E37e": "exploratory",
     "E38a": worst_a < 1e-12,
     "E38b": all(x < 1e-9 for x in worst_b.values()),
     "E38c": "exploratory",
     "E39a": worst_c < 1e-12 and worst_sign < 1e-12,
     "E39b": all(x["diff"] < 1e-12 and abs(x["odd_total"] - x["odd_pred"]) < 1e-12 for x in e39["hadamard"].values()),
     "E39c": worst_low < 1e-12 and not missing}
save("E37_E39_fields", __file__, dict(class_numbers_by_forms=H_FORMS, E37=e37, E38=e38, E39=e39, verdicts=v), t0)
