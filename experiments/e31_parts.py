"""E31 - parts catalog and data sheets. Writes results/E31_parts.json and PARTS_CATALOG.md.

Every part is recomputed with the exact CRT; certified nodes are compared with their certificates; every part is
checked against Theorem 2 (2 states, ticks T/2 apart, flip set = planes with v2(m) = v2(T)); parts with T <= 10^7 are
also checked tick by tick against brute force.
Usage: python experiments/e31_parts.py
"""
import math
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab.core import hit_indicator, v2  # noqa
from lab.parts import catalog, certificate_check  # noqa
from lab.record import save  # noqa

t0 = time.time()
ROOT = Path(__file__).resolve().parents[1]
parts = catalog()
sheets, fails = [], []
for p in parts:
    s = p.sheet()
    a, b = p.ticks
    cert = certificate_check(p)
    w0, w1 = s["class_words"]
    flips = [i for i in range(len(p.planes)) if w0[i] != w1[i]]
    bf = None
    if p.T <= 10 ** 7:
        ok = np.ones(p.T, bool)
        t = np.arange(p.T)
        for (pr, d), m in zip(p.planes, p.m):
            ok &= hit_indicator(pr, 10, 3, 1, d)[t % m]
        bf = [int(x) for x in np.nonzero(ok)[0]] == p.ticks
    checks = dict(two_states=p.N == 2, half_period=(b - a) == p.T // 2, flip_set_law=flips == p.flip_set,
                  certificate=cert, brute_force=bf)
    s["checks"] = checks
    sheets.append(s)
    if not all(v in (True, None) for v in checks.values()):
        fails.append((p.name, checks))
print(f"{len(parts)} parts; failures: {fails}")

# coupling data between every pair of parts: g, working offsets (as the engine builds them), write shift
pairs = []
for i, A in enumerate(parts):
    for B in parts[i + 1:]:
        g = math.gcd(A.T, B.T)
        k = (B.ticks[0] - A.ticks[0]) % g
        pairs.append(dict(A=A.name, B=B.name, g=g, working_offsets=[k, k + g // 2], write_shift=g // 2,
                          v2_write_shift=v2(g // 2)))

# PARTS_CATALOG.md
fam_order = ["11-plane", "14-plane", "7-plane", "small", "inner"]
lines = ["# Parts catalog (Phase 5 data sheets)", "",
         "Every part is a two-state roster in base 10, recomputed exactly and checked (E31). Machine-readable sheets, "
         "with class words, per-plane class-number terms and the coupling data for every pair of parts: "
         "`results/E31_parts.json`. Theorem 2 (every admissible tick t has its partner t + T/2) is Thomas's, from the "
         "node research (DOI 10.5281/zenodo.24639104).", "",
         "Columns: planes as p@dial; T = period; v2 = power of 2 in T; ticks a, a + T/2; flip = planes whose class "
         "bit flips between the two ticks; parity = even-minus-odd Hit readout over T (a weighted sum of class numbers "
         "h(-3p), E18 and Phase 4 E26c).", "",
         "| part | family | planes | T | v2 | ticks | flip | parity | from |", "|---|---|---|---|---|---|---|---|---|"]
for fam in fam_order:
    for s in sheets:
        if s["family"] != fam:
            continue
        pl = " ".join(f"{x['p']}@{x['dial']}" if x["dial"] else str(x["p"]) for x in s["planes"])
        fl = ",".join(str(s["planes"][i]["p"]) for i in s["flip_set"])
        lines.append(f"| {s['name']} | {fam} | {pl} | {s['T']:,} | {s['v2_T']} | {s['ticks'][0]:,}, {s['ticks'][1]:,} | "
                     f"{fl} | {s['parity_readout']:,} | {s['source']} |")
(ROOT / "PARTS_CATALOG.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

save("E31_parts", __file__, dict(
    parts=sheets, couplings=pairs, count=len(parts),
    by_family={f: sum(s["family"] == f for s in sheets) for f in fam_order},
    brute_force_checked=sum(s["checks"]["brute_force"] is not None for s in sheets),
    certificates_checked=sum(s["checks"]["certificate"] is not None for s in sheets),
    verdicts={"E31": not fails}), t0)
