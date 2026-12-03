"""E32 / E33a-b - engine laws on seeded random constructs of catalog parts, every write pattern.

Scored mode: "sequential" (the construct definition committed in PREDICTIONS_PHASE5.md).
Comparison (exploratory): "absolute" (each write moves its own part only, by h_i = gcd(T_i, lcm of the others)/2).
Usage: python experiments/e32_e33_engine_laws.py [N_CONSTRUCTS=2000] [SEED=31]
"""
import math
import random
import sys
import time
from collections import Counter
from functools import lru_cache
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab.core import hit_indicator, v2  # noqa
from lab.engine import Construct, all_writes  # noqa
from lab.parts import catalog  # noqa
from lab.record import save  # noqa

t0 = time.time()
NC = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 31
JMAX = 8
parts = catalog()
rng = random.Random(SEED)


def rank2(rows):
    rows, r = [list(x) for x in rows], 0
    for c in range(len(rows[0]) if rows else 0):
        piv = next((i for i in range(r, len(rows)) if rows[i][c]), None)
        if piv is None:
            continue
        rows[r], rows[piv] = rows[piv], rows[r]
        for i in range(len(rows)):
            if i != r and rows[i][c]:
                rows[i] = [a ^ b for a, b in zip(rows[i], rows[r])]
        r += 1
    return r


@lru_cache(maxsize=None)
def base_profile(p, j):
    """Hits of plane p at dial 0 counted by tick residue mod 2^j over one period (None if 2^j does not divide m)."""
    h = hit_indicator(p, 10, 3, 1, 0)
    q = 2 ** j
    if len(h) % q:
        return None
    return tuple(int(h[r::q].sum()) for r in range(q))


def profile(p, dial, j):
    b = base_profile(p, j)
    if b is None:
        return None
    q = 2 ** j
    return tuple(b[(r + dial) % q] for r in range(q))


def predicted_effect(c: Construct, i: int):
    """Write-matrix rules (1)-(3) of PREDICTIONS_PHASE5.md, in pattern coordinates (pinned bits, then relations)."""
    pin, car = c.pinned, c.carriers
    eff = [0] * (len(pin) + len(car) - 1)
    if i in pin:
        eff[pin.index(i)] = 1
    elif len(car) == 1:
        lev = v2(math.lcm(*[p.T for j, p in enumerate(c.parts) if j != i]))
        for k, j in enumerate(pin):
            if v2(c.parts[j].T) == lev:
                eff[k] = 1
    else:
        if i == car[0]:
            for k in range(len(car) - 1):
                eff[len(pin) + k] = 1
        else:
            eff[len(pin) + car.index(i) - 1] = 1
    return tuple(eff)


def study(ps, mode):
    n = len(ps)
    W = list(all_writes(n - 1))
    cs = {w: Construct(ps, w, mode) for w in W}
    c0 = cs[W[0]]
    L = c0.L
    pred_car = [i for i, p in enumerate(ps) if v2(p.T) == v2(L)]
    r = dict(n=n, L=L, v2_L=v2(L), parts=[p.name for p in ps])
    r["all_N2"] = all(c.N == 2 for c in cs.values())
    if not r["all_N2"]:
        return r
    r["carrier_law"] = all(c.carriers == pred_car for c in cs.values())
    r["carriers"], r["tied"] = pred_car, len(pred_car) > 1
    pats = {w: c.pattern() for w, c in cs.items()}
    z = pats[W[0]]
    eff = [tuple(a ^ b for a, b in zip(pats[tuple(int(k == i) for k in range(n - 1))], z)) for i in range(n - 1)]
    lin = all(pats[w] == tuple(zz ^ (sum(b * e[k] for b, e in zip(w, eff)) % 2) for k, zz in enumerate(z)) for w in W)
    rk = rank2(eff) if eff else 0
    r["linear"], r["rank"], r["rank_expected"] = lin, rk, len(c0.pinned) + len(pred_car) - 1
    r["all_patterns_reached"] = len(set(pats.values())) == 2 ** (n - 1)
    if r["carrier_law"]:
        pe = [predicted_effect(c0, i) for i in range(1, n)]
        r["write_matrix_rule"] = pe == eff
        r["write_matrix_mismatch_rows"] = [i + 1 for i in range(n - 1) if pe[i] != eff[i]]
        if r["tied"]:
            vals = [set() for _ in range(len(pred_car) - 1)]
            for p_ in pats.values():
                for k in range(len(pred_car) - 1):
                    vals[k].add(p_[len(c0.pinned) + k])
            r["tied_both_values"] = all(len(v) == 2 for v in vals)
    # E32e readout: class words at X and X + L/2 differ exactly on planes with v2(m) = v2(L), all inside carriers
    ok_e = True
    for c in (cs[W[0]], cs[W[-1]]):
        a, b = c.read(0)["words"], c.read(1)["words"]
        for k, (p, wa, wb) in enumerate(zip(ps, a, b)):
            for q, m in enumerate(p.m):
                if (wa[q] != wb[q]) != (v2(m) == v2(L)):
                    ok_e = False
    r["readout_law"] = ok_e
    # E33a parity readout under writes
    pr = {c.parity_readout() for c in cs.values()}
    r["parity_invariant"], r["parity_values"] = len(pr) == 1, sorted(pr)
    # E33b residue profiles: write i from the zero pattern
    shifts, ok_b, low_change = [], True, 0
    for i in range(1, n):
        w = tuple(int(k == i - 1) for k in range(n - 1))
        c1 = cs[w]
        h = (c1.offsets[i] - c0.offsets[i]) % L
        shifts.append(h)
        vh = v2(h) if h else 99
        for k, p in enumerate(ps):
            for (pr_, d) in p.planes:
                for j in range(1, min(JMAX, v2(L)) + 1):
                    old, new = profile(pr_, d + c0.offsets[k], j), profile(pr_, d + c1.offsets[k], j)
                    if old is None or old == new:
                        continue
                    if j <= vh:
                        ok_b = False
                        low_change += 1
                    elif j == vh + 1:
                        q = 2 ** j
                        if new != tuple(old[(r + q // 2) % q] for r in range(q)):
                            ok_b = False
    r["write_shifts_even"] = all(h % 2 == 0 for h in shifts)
    r["write_shift_v2"] = [v2(h) if h else None for h in shifts]
    r["profile_law"], r["profile_low_level_changes"] = ok_b, low_change
    return r


constructs = []
while len(constructs) < NC:
    k = rng.randint(2, 5)
    constructs.append(rng.sample(parts, k))
rows = {"sequential": [], "absolute": []}
for idx, ps in enumerate(constructs):
    for mode in rows:
        rows[mode].append(study(ps, mode))
    if idx % 250 == 0:
        print(idx, round(time.time() - t0), "s", flush=True)


def tally(rs):
    ok = [r for r in rs if r["all_N2"]]
    T = lambda key: (sum(bool(r.get(key)) for r in ok), sum(key in r for r in ok))
    return dict(constructs=len(rs), all_writes_two_state=len(ok), carrier_law=T("carrier_law"), linear=T("linear"),
                rank_as_expected=(sum(r["rank"] == r["rank_expected"] for r in ok), len(ok)),
                all_patterns_reached=T("all_patterns_reached"), write_matrix_rule=T("write_matrix_rule"),
                tied_both_values=T("tied_both_values"), readout_law=T("readout_law"),
                parity_invariant=T("parity_invariant"), write_shifts_even=T("write_shifts_even"),
                profile_law=T("profile_law"), sizes=dict(Counter(r["n"] for r in rs)),
                tied_constructs=sum(r.get("tied", False) for r in ok))


summary = {m: tally(rs) for m, rs in rows.items()}
for m, s in summary.items():
    print(m, s)
S = summary["sequential"]
full = lambda t: t[0] == t[1] and t[1] > 0
verdicts = {"E32a": full(S["carrier_law"]) and S["all_writes_two_state"] == S["constructs"],
            "E32b": S["all_writes_two_state"] == S["constructs"] and full(S["linear"]) and full(S["rank_as_expected"])
            and full(S["all_patterns_reached"]),
            "E32c": full(S["write_matrix_rule"]), "E32d": full(S["tied_both_values"]), "E32e": full(S["readout_law"]),
            "E33a": full(S["parity_invariant"]), "E33b": full(S["write_shifts_even"]) and full(S["profile_law"])}
fails = {m: {k: [dict(parts=r["parts"], L=r["L"], **{x: r.get(x) for x in ("carriers", "parity_values", "write_shift_v2",
                                                                         "write_matrix_mismatch_rows", "profile_low_level_changes")})
                 for r in rs if r["all_N2"] and r.get(k) is False][:12]
             for k in ("carrier_law", "linear", "write_matrix_rule", "parity_invariant", "write_shifts_even", "profile_law",
                       "readout_law", "tied_both_values", "all_patterns_reached")}
         for m, rs in rows.items()}
save("E32_E33_engine_laws", __file__, dict(parameters=dict(constructs=NC, seed=SEED, sizes="2-5 parts", jmax=JMAX),
                                          summary=summary, failure_examples=fails, verdicts=verdicts), t0)
