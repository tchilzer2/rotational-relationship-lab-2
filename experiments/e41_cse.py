"""E41 - the CSE toolkit (E41a) and shaping at scale (E41b). Predictions: PREDICTIONS_PHASE6.md, Part B.

E41a: lab/cse.CSE.predict (data sheets only) against lab/engine.Construct (direct mode) on 2,000 seeded constructs of
2-5 catalog parts, every write pattern, both Auxiliary Control phases: ticks, part states, pinned pattern, class words.
E41b: every construct of 3-5 catalog parts (parts in catalog order), from the data sheets alone: the time-carrying
parts (Delta_i != 0), and the largest set of them whose input level -> output tick map is strictly increasing.
Usage: python experiments/e41_cse.py
"""
import itertools
import random
import sys
import time
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab.cse import CSE  # noqa
from lab.engine import Construct, all_writes  # noqa
from lab.parts import catalog  # noqa
from lab.record import save  # noqa

CAT = catalog()


def search(first):
    """All constructs whose first part is CAT[first] (3-5 parts, increasing catalog indices)."""
    hist, best = Counter(), []
    for size in (3, 4, 5):
        for rest in itertools.combinations(range(first + 1, len(CAT)), size - 1):
            idx = (first,) + rest
            e = CSE([CAT[i] for i in idx])
            tp = e.time_parts
            top = 0
            for k in range(len(tp), 1, -1):
                for sub in itertools.combinations(tp, k):
                    if e.ordered_map(list(sub))[1]:
                        top = k
                        break
                if top:
                    break
            hist[(size, len(tp), top)] += 1
            if top >= 3:
                ticks, _, order = e.ordered_map(list(sub))
                best.append(dict(parts=[CAT[i].name for i in idx], ordered_bits=top,
                                 bit_to_part=[e.parts[i].name for i in order],
                                 deltas=[e.delta[i] for i in order], L2=e.L2, ticks=ticks))
    return hist, best


if __name__ == "__main__":
    t0 = time.time()
    # E41a
    rng = random.Random(41)
    agree = checked = 0
    bad = []
    for _ in range(2000):
        ps = rng.sample(CAT, rng.randint(2, 5))
        e = CSE(ps)
        ok = True
        for w in all_writes(len(ps) - 1):
            c = Construct(ps, w, "direct")
            for ph in (0, 1):
                pr, rd = e.predict(w, ph), c.read(ph)
                ok &= (tuple(pr["ticks"]) == tuple(c.ticks) and pr["tick"] == rd["tick"]
                       and pr["states"] == rd["states"] and pr["pattern"] == rd["pattern"]
                       and pr["words"] == rd["words"])
        checked += 1
        agree += ok
        if not ok and len(bad) < 10:
            bad.append([p.name for p in ps])
    print(f"E41a: {agree}/{checked} constructs agree ({time.time() - t0:.0f}s)", flush=True)
    # E41b
    with Pool(14) as pool:
        parts_out = pool.map(search, range(len(CAT) - 2), chunksize=1)
    hist, best = Counter(), []
    for h, b in parts_out:
        hist.update(h)
        best += b
    total = sum(hist.values())
    by_top = Counter()
    for (size, ntime, top), c in hist.items():
        by_top[top] += c
    by_time = Counter()
    for (size, ntime, top), c in hist.items():
        by_time[ntime] += c
    best.sort(key=lambda d: (-d["ordered_bits"], -min(b - a for a, b in zip(d["ticks"], d["ticks"][1:])) / d["L2"]))
    print("E41b:", total, "constructs; ordered bits:", dict(sorted(by_top.items())), "time parts:",
          dict(sorted(by_time.items())), f"({time.time() - t0:.0f}s)", flush=True)
    save("E41_cse", __file__, dict(
        E41a=dict(constructs=checked, agree=agree, failures=bad),
        E41b=dict(constructs=total, by_ordered_bits={str(k): v for k, v in sorted(by_top.items())},
                  by_time_parts={str(k): v for k, v in sorted(by_time.items())},
                  histogram=[dict(size=s, time_parts=n, ordered_bits=t, count=c) for (s, n, t), c in
                             sorted(hist.items())],
                  three_or_more=len(best), examples=best[:20]),
        verdicts={"E41a": agree == checked, "E41b": "exploratory"}), t0)
