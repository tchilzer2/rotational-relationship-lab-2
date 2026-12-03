"""E41b extension (exploratory, run after E41b): for every construct of 3-5 catalog parts with three time-carrying
parts, try every assignment of the 3 input bits to the parts (6 orders) under plain binary and Gray coding, and
count strictly increasing maps (input level -> output tick). Usage: python experiments/e41c_three_bit_orders.py"""
import itertools
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab.cse import CSE  # noqa
from lab.inputs import gray  # noqa
from lab.parts import catalog  # noqa
from lab.record import save  # noqa

t0 = time.time()
CAT = catalog()
found, n3, best_gap = [], 0, None
for size in (3, 4, 5):
    for idx in itertools.combinations(range(len(CAT)), size):
        e = CSE([CAT[i] for i in idx])
        if len(e.time_parts) != 3:
            continue
        n3 += 1
        for perm in itertools.permutations(e.time_parts):
            for code, enc in (("binary", lambda l: l), ("gray", gray)):
                ticks = [(e.X0 + sum(((enc(l) >> k) & 1) * e.delta[i] for k, i in enumerate(perm))) % e.L2
                         for l in range(8)]
                inc = all(b > a for a, b in zip(ticks, ticks[1:]))
                dec = all(b < a for a, b in zip(ticks, ticks[1:]))
                if inc or dec:
                    found.append(dict(parts=[CAT[i].name for i in idx], code=code, direction="up" if inc else "down",
                                      bit_to_part=[e.parts[i].name for i in perm],
                                      deltas=[e.delta[i] for i in perm], L2=e.L2, ticks=ticks))
print(n3, "constructs with 3 time parts;", len(found), "ordered 3-bit maps", f"({time.time() - t0:.0f}s)")
save("E41c_three_bit_orders", __file__, dict(constructs_with_three_time_parts=n3, ordered_maps=len(found),
                                              examples=found[:20]), t0)
