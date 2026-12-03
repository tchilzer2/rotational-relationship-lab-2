"""Phase 5 exploration (not a scored experiment): carrier/pinned roles and the offset write law.

For each recorded coupled construct (the three three-node clocks, and the 96-plane construct of all nine nodes at
offsets [0, 2209939200, 87696] between the clocks), every node's offset is shifted by
h_i = gcd(T_i, lcm of the other nodes' periods) / 2, in all 2^n combinations. It reports N for each combination,
which nodes switch between the two states (carriers) and which are pinned, the number of distinct pinned patterns,
whether they are GF(2)-linear in the shift bits, and the rank of the write matrix.
Usage: python experiments/p5_write_law_explore.py
"""
import itertools
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab.core import joint_ticks, v2  # noqa
from lab.nodes import certificate_clocks, certificate_nodes  # noqa

cn = certificate_nodes()


def run(names, offs):
    """Coupled ticks (node at offset o is in local tick t + o) and each node's state index at each tick."""
    sets = [[(x - o) % cn[n][0].T for x in cn[n][1]] for n, o in zip(names, offs)]
    tk, T = joint_ticks(sets, [cn[n][0].T for n in names])
    return tk, T, [[cn[n][1].index((t + o) % cn[n][0].T) for n, o in zip(names, offs)] for t in tk]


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


def study(label, names, offs):
    tk, T, st = run(names, offs)
    print(f"\n{label}: {len(names)} nodes, T = {T}, v2(T) = {v2(T)}, N = {len(tk)}")
    for i, n in enumerate(names):
        print(f"  {n:12s} v2 = {v2(cn[n][0].T):>2}  {'CARRIER' if st[0][i] != st[1][i] else 'pinned at ' + str(st[0][i])}")
    pinned = [i for i in range(len(names)) if st[0][i] == st[1][i]]
    half = [math.gcd(cn[n][0].T, math.lcm(*[cn[m][0].T for j, m in enumerate(names) if j != i])) // 2
            for i, n in enumerate(names)]
    Ns, pats = set(), {}
    for bits in itertools.product((0, 1), repeat=len(names)):
        tk2, _, st2 = run(names, [o + b * h for o, b, h in zip(offs, bits, half)])
        Ns.add(len(tk2))
        if len(tk2) == 2:
            pats[bits] = tuple(st2[0][i] for i in pinned)
    zero = pats[(0,) * len(names)]
    unit = [tuple(int(j == i) for j in range(len(names))) for i in range(len(names))]
    eff = [tuple(a ^ b for a, b in zip(pats[u], zero)) for u in unit]
    linear = all(tuple(z ^ (sum(b * e[k] for b, e in zip(bits, eff)) % 2) for k, z in enumerate(zero)) == p
                 for bits, p in pats.items())
    print(f"  N over all {2 ** len(names)} shift combinations: {sorted(Ns)}; distinct pinned patterns: "
          f"{len(set(pats.values()))} of {2 ** len(pinned)}; GF(2)-linear: {linear}; write-matrix rank: {rank2(eff)}")
    print("  write matrix (row = shifted node, columns = pinned nodes " + ", ".join(names[i] for i in pinned) + ")")
    for n, e in zip(names, eff):
        print(f"    {n:12s} {e}")


clocks = certificate_clocks()
for c in clocks:
    study(c["name"], c["nodes"], list(c["offsets"]))
names, offs = [], []
for c, K in zip(clocks, [0, 2209939200, 87696]):
    for n, o in zip(c["nodes"], c["offsets"]):
        names.append(n)
        offs.append(o + K)
study("96-plane construct", names, offs)
