"""E40 - accuracy: CSE known-answer ladders for noisy quantum machines (simulated noise). Predictions:
PREDICTIONS_PHASE6.md, Part B.

E40a (readout noise only): 24 ladder circuits (17 x 257 Hit products, seeded writes) with exactly known outputs fit
per-bit readout flip rates from marginals; the fitted rates correct 26 held-out circuits (17 x 257 class products,
plane 257 alone). 20,000 shots per circuit.
E40b (exploratory; gate noise by Pauli trajectories plus the same readout noise): selection-rule leakage as a noise
gauge, write averaging, and the Auxiliary Control under noise.
Usage: python experiments/e40_accuracy.py
"""
import random
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab.qfields import distribution, plane_field, product_field, run_ops, spectral_qasm, spectrum_exact  # noqa
from lab.record import save  # noqa

NB = 8
SHOTS = 20000
rs = random.Random(40)
E0 = [rs.uniform(0.01, 0.08) for _ in range(NB)]
E1 = [rs.uniform(0.01, 0.08) for _ in range(NB)]
tv = lambda a, b: 0.5 * float(np.abs(np.asarray(a) - np.asarray(b)).sum())


def readout(ys, rng):
    bits = (ys[:, None] >> np.arange(NB)) & 1
    u = rng.random(bits.shape)
    flip = np.where(bits == 0, u < np.array(E0), u < np.array(E1))
    return ((bits ^ flip) << np.arange(NB)).sum(1)


def outcomes(psi, meas):
    probs = np.abs(psi) ** 2
    idx = np.arange(len(probs), dtype=np.int64)
    y = np.zeros(len(idx), np.int64)
    for j, q in enumerate(meas):
        y |= ((idx >> q) & 1) << j
    return np.bincount(y, weights=probs, minlength=2 ** len(meas))


def job(args):
    """(qasm, shots, p2, trajectories, seed) -> counts with gate noise (p1 = p2/10) and the readout noise."""
    q, shots, p2, traj, seed = args
    rng = np.random.default_rng(seed)
    counts = np.zeros(2 ** NB, np.int64)
    per = [shots // traj + (1 if i < shots % traj else 0) for i in range(traj)]
    for k in per:
        psi, meas, _ = run_ops(q, {"p1": p2 / 10, "p2": p2} if p2 else None, rng)
        d = outcomes(psi, meas)
        ys = readout(rng.choice(len(d), k, p=d / d.sum()), rng)
        counts += np.bincount(ys, minlength=2 ** NB)
    return counts


def fit_rates(X, Y):
    """Least squares q_j = e0_j + (1 - e0_j - e1_j) P_j(1) per bit; minimum-norm solution when the ladder gives no
    variation in P_j(1) (then the two rates are not separately identifiable). Returns e0, e1, identifiable flags."""
    e0, e1, ok = [], [], []
    for j in range(NB):
        A = np.c_[np.ones(len(X)), X[:, j]]
        (icpt, slope) = np.linalg.pinv(A) @ Y[:, j]
        e0.append(float(icpt)); e1.append(float(1 - slope - icpt)); ok.append(bool(np.ptp(X[:, j]) > 1e-9))
    return e0, e1, ok


def marginals(P):
    y = np.arange(2 ** NB)
    return np.array([P[((y >> j) & 1) == 1].sum() for j in range(NB)])


def mitigate(freq, e0, e1):
    t = freq.reshape((2,) * NB)
    for j in range(NB):
        Minv = np.linalg.inv(np.array([[1 - e0[j], e1[j]], [e0[j], 1 - e1[j]]]))
        t = np.moveaxis(np.tensordot(Minv, t, axes=([1], [NB - 1 - j])), 0, NB - 1 - j)
    return t.reshape(-1)


if __name__ == "__main__":
    t0 = time.time()
    rw = random.Random(40)
    ladder = [product_field(NB, [(17, "hit", rw.randrange(16)), (257, "hit", rw.randrange(256))]) for _ in range(24)]
    held = [product_field(NB, [(17, "class", rw.randrange(16)), (257, "class", rw.randrange(256))]) for _ in range(24)]
    held += [plane_field(257, "hit"), plane_field(257, "class")]
    rng = np.random.default_rng(40)

    def run_readout_only(f):
        d, _ = distribution(spectral_qasm(f, "E40"))
        ys = readout(rng.choice(len(d), SHOTS, p=d / d.sum()), rng)
        return np.bincount(ys, minlength=2 ** NB) / SHOTS

    obs_l = [run_readout_only(f) for f in ladder]
    X = np.array([marginals(spectrum_exact(f)) for f in ladder])
    Y = np.array([marginals(o) for o in obs_l])
    e0c, e1c, ident = fit_rates(X, Y)
    fit_err = max(max(abs(a - b) for a, b in zip(e0c, E0)), max(abs(a - b) for a, b in zip(e1c, E1)))
    def held_rows(fields, e0, e1):
        out = []
        for f in fields:
            ex = spectrum_exact(f)
            o = run_readout_only(f)
            mit = mitigate(o, e0, e1)
            floor = np.bincount(rng.choice(256, SHOTS, p=ex / ex.sum()), minlength=256) / SHOTS
            out.append(dict(tv_raw=tv(o, ex), tv_mitigated=tv(mit, ex), tv_noiseless_shots=tv(floor, ex)))
        return out

    rows = held_rows(held, e0c, e1c)
    improved = sum(r["tv_mitigated"] < r["tv_raw"] for r in rows)
    print(f"E40a (as committed): fit error {fit_err:.4f}; identifiable bits {ident}; improved {improved}/{len(rows)}; "
          f"mean TV raw {np.mean([r['tv_raw'] for r in rows]):.4f} -> {np.mean([r['tv_mitigated'] for r in rows]):.4f}",
          flush=True)
    # exploratory, after the committed ladder proved blind on the low bits: the write-invariance law of low-bit
    # marginals, and a mixed-family ladder
    y8 = np.arange(256)
    inv = {}
    for k1 in ("hit", "class"):
        for k2 in ("hit", "class"):
            M = np.array([marginals(spectrum_exact(product_field(NB, [(17, k1, o1), (257, k2, o2)])))
                          for o1 in range(16) for o2 in range(256)])
            inv[f"17{k1}_x_257{k2}"] = [float(x) for x in np.ptp(M, 0)]
    fams = [plane_field(17, "hit"), plane_field(17, "class"), plane_field(257, "hit"), plane_field(257, "class")]
    fams = [np.tile(f, 256 // len(f)) for f in fams]
    rm = random.Random(4040)
    for _ in range(5):
        for k1 in ("hit", "class"):
            for k2 in ("hit", "class"):
                fams.append(product_field(NB, [(17, k1, rm.randrange(16)), (257, k2, rm.randrange(256))]))
    fams = fams[:24]
    Xm = np.array([marginals(spectrum_exact(f)) for f in fams])
    Ym = np.array([marginals(run_readout_only(f)) for f in fams])
    e0f, e1f, identm = fit_rates(Xm, Ym)
    fit_err_m = max(max(abs(a - b) for a, b in zip(e0f, E0)), max(abs(a - b) for a, b in zip(e1f, E1)))
    rows_m = held_rows(held[:24], e0f, e1f)
    improved_m = sum(r["tv_mitigated"] < r["tv_raw"] for r in rows_m)
    print(f"E40a' (mixed ladder): fit error {fit_err_m:.4f}; identifiable {identm}; improved {improved_m}/24; "
          f"mean TV raw {np.mean([r['tv_raw'] for r in rows_m]):.4f} -> "
          f"{np.mean([r['tv_mitigated'] for r in rows_m]):.4f} "
          f"(shot floor {np.mean([r['tv_noiseless_shots'] for r in rows_m]):.4f}) ({time.time() - t0:.0f}s)", flush=True)
    e40a = dict(true_e0=E0, true_e1=E1, fit_e0=e0c, fit_e1=e1c, identifiable=ident, max_fit_error=fit_err,
                held_out=rows, improved=improved,
                low_bit_marginal_range_over_4096_writes=inv,
                mixed_ladder=dict(fit_e0=e0f, fit_e1=e1f, identifiable=identm, max_fit_error=fit_err_m,
                                  held_out=rows_m, improved=improved_m))

    # E40b - gate noise
    P2 = [0.001, 0.003, 0.01, 0.03]
    TRAJ = 100
    leak_fields = [plane_field(257, "hit")] + [product_field(NB, [(17, "hit", rw.randrange(16)),
                                                                  (257, "hit", rw.randrange(256))]) for _ in range(4)]
    moves = rw.sample(range(256), 16)
    f257c = plane_field(257, "class")
    jobs, keys = [], []
    for p2 in P2:
        for i, f in enumerate(leak_fields):
            jobs.append((spectral_qasm(f, "leak"), SHOTS, p2, TRAJ, len(jobs)))
            keys.append(("leak", p2, i))
        for rep in range(3):
            jobs.append((spectral_qasm(plane_field(257, "hit"), "single"), SHOTS, p2, TRAJ, len(jobs)))
            keys.append(("single", p2, rep))
            for o in moves:
                jobs.append((spectral_qasm(np.roll(plane_field(257, "hit"), -o), "avg"), SHOTS // 16, p2,
                             max(1, TRAJ // 16), len(jobs)))
                keys.append(("avg", p2, rep))
        for x in (False, True):
            for rep in range(2):
                jobs.append((spectral_qasm(f257c, "ctl", pre_x_top=x), SHOTS, p2, TRAJ, len(jobs)))
                keys.append(("ctl", p2, (x, rep)))
    print(len(jobs), "noisy jobs", flush=True)
    with Pool(14) as pool:
        res = pool.map(job, jobs, chunksize=1)
    leak, avg, ctl = [], {}, {}
    for k, c in zip(keys, res):
        kind, p2, i = k
        fr = c / c.sum()
        if kind == "leak":
            ex = spectrum_exact(leak_fields[i])
            mit = mitigate(fr, e0f, e1f)
            leak.append(dict(p2=p2, field=i, odd_weight_raw=float(fr[1::2].sum()),
                             odd_weight_mitigated=float(mit[1::2].sum()), tv_raw=tv(fr, ex), tv_mitigated=tv(mit, ex)))
        elif kind in ("single", "avg"):
            avg.setdefault((p2, i, kind), np.zeros(256))
            avg[(p2, i, kind)] += c
        else:
            ctl[(p2, i)] = fr
    ex257 = spectrum_exact(plane_field(257, "hit"))
    avg_rows = []
    for (p2, rep, kind), c in sorted(avg.items()):
        avg_rows.append(dict(p2=p2, rep=rep, kind=kind, tv=tv(c / c.sum(), ex257),
                             tv_mitigated=tv(mitigate(c / c.sum(), e0f, e1f), ex257)))
    ctl_rows = []
    for p2 in P2:
        ctl_rows.append(dict(p2=p2, tv_with_vs_without=tv(ctl[(p2, (False, 0))], ctl[(p2, (True, 0))]),
                             tv_same_circuit_twice=tv(ctl[(p2, (False, 0))], ctl[(p2, (False, 1))]),
                             tv_with_vs_without_2=tv(ctl[(p2, (False, 1))], ctl[(p2, (True, 1))])))
    lw = np.array([r["odd_weight_mitigated"] for r in leak])
    te = np.array([r["tv_mitigated"] for r in leak])
    corr = float(np.corrcoef(lw, te)[0, 1])
    print("E40b leakage-vs-error correlation", round(corr, 3), flush=True)
    for r in avg_rows:
        print("avg", r, flush=True)
    for r in ctl_rows:
        print("ctl", r, flush=True)
    save("E40_accuracy", __file__, dict(shots=SHOTS, E40a=e40a,
                                        E40b=dict(p2_levels=P2, trajectories=TRAJ, leakage=leak,
                                                  leakage_vs_error_corr=corr, write_averaging=avg_rows,
                                                  control=ctl_rows),
                                        verdicts={"E40a": fit_err <= 0.01 and improved == len(rows),
                                                  "E40b": "exploratory"}), t0)
