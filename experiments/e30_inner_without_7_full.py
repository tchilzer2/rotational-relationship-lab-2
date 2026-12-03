"""E30 - complete search for inner nodes of the 33-plane core clock that do not use plane 7.

Extends E28b (which stopped at 5 planes and skipped any roster whose intermediate state list passed 200,000) to
every sub-roster of 2..K_MAX planes with p < P_BOUND, with no cap. Planes are sorted by period and subsets are
walked as a prefix tree, so each roster's admissible ticks come from its parent's ticks by one exact CRT merge.
A roster with no admissible tick is pruned with all its supersets (adding a plane can only remove ticks).

For every two-state roster it records: planes and owning nodes, T, ticks, whether it is minimal (no two-state
roster strictly inside it), and the nesting law for every two-state roster one size smaller inside it.

Usage: python experiments/e30_inner_without_7_full.py [K_MAX=6] [P_BOUND=2000]
"""
import json
import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab.core import Plane, merge, plane_phases, v2  # noqa
from lab.nodes import certificate_clocks, certificate_nodes  # noqa
from lab.record import RESULTS, save  # noqa

t0 = time.time()
K_MAX = int(sys.argv[1]) if len(sys.argv) > 1 else 6
PB = int(sys.argv[2]) if len(sys.argv) > 2 else 2000
cn = certificate_nodes()
clock = certificate_clocks()[0]
planes, owner = [], []
for j, (name, o) in enumerate(zip(clock["nodes"], clock["offsets"])):
    for p in cn[name][0].primes:
        if p < PB and p != 7:
            planes.append(Plane(p, 10, 1, o))
            owner.append(j)
order_ = sorted(range(len(planes)), key=lambda i: (planes[i].m, planes[i].p, owner[i]))
planes = [planes[i] for i in order_]
owner = [owner[i] for i in order_]
M = [pl.m for pl in planes]
PH = [[int(x) for x in plane_phases(pl)] for pl in planes]
names = clock["nodes"]
n = len(planes)


def step(states, period, i):
    g = math.gcd(period, M[i])
    buckets = {}
    for x in PH[i]:
        buckets.setdefault(x % g, []).append(x)
    out = [merge(a, period, x, M[i]) for a in states for x in buckets.get(a % g, ())]
    return out, math.lcm(period, M[i])


found = {k: [] for k in range(2, K_MAX + 1)}   # size -> list of (idx tuple, T, ticks)
visited = {k: 0 for k in range(1, K_MAX + 1)}
pruned_empty = {k: 0 for k in range(1, K_MAX + 1)}
max_states = 0
progress = RESULTS / "E30_progress.txt"


def dfs(start, chosen, states, period):
    global max_states
    for i in range(start, n):
        new, T = step(states, period, i)
        k = len(chosen) + 1
        visited[k] += 1
        max_states = max(max_states, len(new))
        if not new:
            pruned_empty[k] += 1
            continue
        idx = chosen + (i,)
        if k >= 2 and len(new) == 2:
            found[k].append((idx, T, sorted(new)))
        if k < K_MAX:
            dfs(i + 1, idx, new, T)
        if k == 1:
            progress.write_text(f"top-level plane {i + 1}/{n} done after {time.time() - t0:.0f}s; "
                                f"found so far { {s: len(v) for s, v in found.items()} }\n")
            print(f"plane {i + 1}/{n}  {time.time() - t0:.0f}s  { {s: len(v) for s, v in found.items()} }", flush=True)


dfs(0, (), [0], 1)

# minimality and nesting (inner = two-state roster of one size smaller, contained in the outer)
two_state = {idx: (T, tk) for k in found for idx, T, tk in found[k]}
by_size, nest_checks, nest_fail = {}, 0, 0
for k in range(2, K_MAX + 1):
    rows = []
    for idx, T, tk in found[k]:
        inners = [sub for sub in (tuple(x for x in idx if x != y) for y in idx) if sub in two_state]
        nests = []
        for sub in inners:
            Ti, tki = two_state[sub]
            lands = sorted({t % Ti for t in tk})
            both = len(lands) == 2
            law = v2(T) == v2(Ti)
            nest_checks += 1
            nest_fail += both != law
            nests.append(dict(inner=[planes[x].p for x in sub], T_inner=Ti, v2_outer=v2(T), v2_inner=v2(Ti),
                              lands_on_both=both, law_predicts_both=law))
        used = sorted({owner[x] for x in idx})
        rows.append(dict(planes=[(planes[x].p, names[owner[x]]) for x in idx],
                         per_node={names[j]: sum(owner[x] == j for x in idx) for j in used},
                         nodes_used=len(used), T=T, v2_T=v2(T), ticks=tk,
                         minimal=not any(set(s) < set(idx) for s in two_state if len(s) < k),
                         contains_smaller_inner=len(inners) > 0, nesting=nests))
    by_size[k] = dict(count=len(rows), mixed=sum(r["nodes_used"] >= 2 for r in rows),
                      single_node=sum(r["nodes_used"] == 1 for r in rows),
                      three_nodes=sum(r["nodes_used"] == 3 for r in rows),
                      minimal=sum(r["minimal"] for r in rows), rosters=rows)
    print(k, {x: by_size[k][x] for x in ("count", "mixed", "single_node", "three_nodes", "minimal")}, flush=True)

# E28b agreement (sizes it searched)
old = json.loads((RESULTS / "E28b_inner_without_7.json").read_text())["by_size"]
agree = {k: old[str(k)]["count"] == by_size[k]["count"] for k in range(2, min(K_MAX, 5) + 1) if str(k) in old}
smallest = min((k for k in by_size if by_size[k]["count"]), default=None)
save("E30_inner_without_7_full", __file__, dict(
    parameters=dict(k_max=K_MAX, p_bound=PB),
    candidate_planes=[(pl.p, names[owner[i]], pl.m) for i, pl in enumerate(planes)],
    rosters_visited=visited, pruned_empty=pruned_empty, max_intermediate_states=max_states,
    by_size=by_size, smallest_size=smallest, agrees_with_E28b=agree,
    nesting_checks=nest_checks, nesting_failures=nest_fail,
    verdicts={"E30a": all(agree.values()), "E30d": nest_fail == 0}), t0)
progress.unlink(missing_ok=True)
