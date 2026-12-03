"""E33c (exploratory) - do single-plane Hit profiles over ticks mod 4 and mod 8 carry class numbers?

E18 (Phase 3): delta(p) = (Hits at even ticks) - (Hits at odd ticks) = -(3/p) h(-3p) for p = 1 (mod 4). Here, for
full-reptend primes p = 1 (mod 4) in base 10 at dial 0, c_r = Hits at ticks t = r (mod 4) and, for p = 1 (mod 8),
e_r = Hits at t = r (mod 8). Quantities:
  q4a = c0 - c2, q4b = c1 - c3, q4c = (c0 + c2) - (c1 + c3) (= delta, the E18 control),
  q8_r = e_r - e_(r+4) for r = 0..3 (p = 1 mod 8 only).
The Phase 3 relation finder (lab/discovery.py) searches small-rational relations with up to 2 terms from a library
of class numbers (h(-4p), h(-3p), h(-8p), h(-24p)), 1 and p, per residue class of p mod 24, on primes below BOUND/2,
and checks every candidate on the held-out primes BOUND/2 <= p < BOUND. Round 2 adds pairwise products.
Usage: python experiments/e33c_profiles.py [BOUND=60000]
"""
import itertools
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab.core import full_reptend, primes_upto  # noqa
from lab.discovery import Ledger, find_relations  # noqa
from lab.landscape import fast_remainders  # noqa
from lab.record import RESULTS, save  # noqa


def h_of(D, chi):
    """Class number of the fundamental discriminant D < -4: h(D) = -(1/|D|) sum_{0<a<|D|} chi(a) a."""
    a = np.arange(1, abs(D), dtype=np.int64)
    return -int((chi(a) * a).sum()) // abs(D)


def row(p):
    r = fast_remainders(p)
    hit = (p + r) % 3 == 0
    t = np.arange(p - 1)
    c = [int(hit[t % 4 == k].sum()) for k in range(4)]
    L = -np.ones(p, np.int64)
    L[(np.arange(1, p, dtype=np.int64) ** 2) % p] = 1
    L[0] = 0
    chi4 = lambda a: np.where(a % 2 == 0, 0, np.where(a % 4 == 1, 1, -1))
    chi3 = lambda a: np.where(a % 3 == 0, 0, np.where(a % 3 == 1, 1, -1))
    chi8 = lambda a: np.where(a % 2 == 0, 0, np.where((a % 8 == 1) | (a % 8 == 3), 1, -1))  # Kronecker (-8/a)
    chi8p = lambda a: np.where(a % 2 == 0, 0, np.where((a % 8 == 1) | (a % 8 == 7), 1, -1))  # Kronecker (8/a)
    d = dict(p=p, q4a=c[0] - c[2], q4b=c[1] - c[3], q4c=(c[0] + c[2]) - (c[1] + c[3]),
             h4=h_of(-4 * p, lambda a: chi4(a) * L[a % p]), h3=h_of(-3 * p, lambda a: chi3(a) * L[a % p]),
             h8=h_of(-8 * p, lambda a: chi8(a) * L[a % p]),
             h24=h_of(-24 * p, lambda a: chi8p(a) * chi3(a) * L[a % p]), one=1, pv=p)
    if p % 8 == 1:
        e = [int(hit[t % 8 == k].sum()) for k in range(8)]
        for k in range(4):
            d[f"q8_{k}"] = e[k] - e[k + 4]
    return d


if __name__ == "__main__":
    t0 = time.time()
    X = int(sys.argv[1]) if len(sys.argv) > 1 else 60000
    ps = [p for p in primes_upto(X) if p > 7 and p % 4 == 1 and full_reptend(p)]
    with ProcessPoolExecutor(max(1, (os.cpu_count() or 2) - 2)) as ex:
        rows = list(ex.map(row, ps, chunksize=8))
    print("rows", len(rows), round(time.time() - t0), "s", flush=True)
    led = Ledger(RESULTS / "E33c_ledger.jsonl")
    feats = ["h4", "h3", "h8", "h24", "one", "pv"]
    rng = f"train p < {X // 2}, held out {X // 2} <= p < {X}"
    for q in ["q4c", "q4a", "q4b"]:
        for e in find_relations(rows, q, feats, split=X // 2):
            led.add(kind="relation", quantity=q, library=feats, range=rng, **e)
    r8 = [r for r in rows if "q8_0" in r]
    for q in [f"q8_{k}" for k in range(4)]:
        for e in find_relations(r8, q, feats, split=X // 2):
            led.add(kind="relation", quantity=q, library=feats, range=rng + " (p = 1 mod 8)", **e)
    negs = sorted({e["quantity"] for e in led.entries if e["status"] == "negative"})
    prods = []
    for a_, b_ in itertools.combinations_with_replacement(["h4", "h3", "h8", "h24"], 2):
        nm = f"{a_}*{b_}"
        prods.append(nm)
        for r in rows:
            r[nm] = r[a_] * r[b_]
    for q in negs:
        src = r8 if q.startswith("q8") else rows
        for e in find_relations(src, q, feats + prods, split=X // 2):
            led.add(kind="relation", round=2, quantity=q, library=feats + prods, range=rng, **e)
    led.write()
    summ = {}
    for e in led.entries:
        k = (e["quantity"], e.get("round", 1))
        summ.setdefault(f"{k[0]} round {k[1]}", {}).setdefault(e["status"], 0)
        summ[f"{k[0]} round {k[1]}"][e["status"]] += 1
    pos = [dict(quantity=e["quantity"], group=e["group"], relation=e["relation"], train=e["train"], test=e["test"])
           for e in led.entries if e["status"] == "positive"]
    for k, v in summ.items():
        print(k, v)
    for p_ in pos:
        print("POSITIVE", p_)
    # direct comparisons for the record: correlation of q4a, q4b with each invariant
    corr = {q: {f: float(np.corrcoef([r[q] for r in rows], [r[f] for r in rows])[0, 1]) for f in ["h4", "h3", "h8", "h24"]}
            for q in ["q4a", "q4b", "q4c"]}
    save("E33c_profiles", __file__, dict(parameters=dict(bound=X), primes=len(rows), primes_1_mod_8=len(r8),
                                         summary=summ, positives=pos, correlations=corr,
                                         sample=rows[:40], verdicts={"E33c": "exploratory"}), t0)
