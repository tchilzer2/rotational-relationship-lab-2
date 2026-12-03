"""E36a-f - relationships between the data before the engine and after it (Thomas's goal: shape the outcomes of
statistical inputs in predictable ways). Predictions: PREDICTIONS_PHASE5.md, Part 2b.

Engine: direct addressing (every part except the first carrier is written by moving its own offset by
h_i = gcd(T_i, lcm of the others)/2); sequential mode reported alongside where it applies.
Usage: python experiments/e36_before_after.py
"""
import math
import random
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab.core import merge  # noqa
from lab.engine import Construct, all_writes  # noqa
from lab.inputs import Quantizer, gray, load_llm  # noqa
from lab.parts import catalog  # noqa
from lab.qcompile import canonical_distribution  # noqa
from lab.record import RESULTS, save  # noqa

t0 = time.time()
CAT = catalog()
P = {p.name: p for p in CAT}
SHEET_WORDS = {p.name: [p.class_word(t) for t in p.ticks] for p in CAT}
CONSTRUCTS = {"C5": [P[n] for n in ("inner_7_97_17", "triple_17_19_97", "quad_17_19_97_193", "pair_7_19",
                                    "inner5_17_19_61_97_181")],
              "C96": [P[n] for n in ("7core", "17core", "23core", "7extended", "17extended", "23extended",
                                     "7core_7", "17core_7", "23shared_7")]}


def delta_formula(parts, i, h):
    """CRT: Delta = -h (mod T_i/2), Delta = 0 (mod T_j/2) for j != i; returns Delta mod L/2."""
    a, mod = 0, 1
    for j, p in enumerate(parts):
        r = (-h) % (p.T // 2) if j == i else 0
        a = merge(a, mod, r, p.T // 2)
        if a is None:
            return None
        mod = math.lcm(mod, p.T // 2)
    return a % mod, mod


def engine_model(parts):
    """Everything the data sheets give: base construct (built once), written parts, h_i, Delta_i by formula."""
    n = len(parts)
    zero = Construct(parts, (0,) * (n - 1), "direct")
    L2 = zero.L // 2
    deltas, mods = {}, set()
    for i in zero.written:
        d, mod = delta_formula(parts, i, zero.h[i])
        deltas[i] = d
        mods.add(mod)
    return zero, L2, deltas, mods


def predicted_tick(zero, L2, deltas, w):
    return (zero.ticks[0] + sum(s * deltas[i] for i, s in zip(zero.written, w))) % L2


# ---------------- E36b on C5, C96 and 200 random constructs
rng = random.Random(36)
pool = [list(v) for v in CONSTRUCTS.values()] + [rng.sample(CAT, rng.randint(2, 5)) for _ in range(200)]
b_ok, b_checked, b_fail = 0, 0, []
for ps in pool:
    zero, L2, deltas, mods = engine_model(ps)
    good = mods == {L2}
    for w in all_writes(len(ps) - 1):
        c = Construct(ps, w, "direct")
        x = c.ticks[0] % L2
        good &= c.N == 2 and x == predicted_tick(zero, L2, deltas, w) and c.ticks[1] == c.ticks[0] + L2
    b_checked += 1
    b_ok += good
    if not good and len(b_fail) < 10:
        b_fail.append([p.name for p in ps])
print("E36b affine tick law:", b_ok, "/", b_checked, flush=True)

# ---------------- sources (identical construction to E34)
rows = load_llm(RESULTS / "E34_llm_stats.jsonl")
src = {}
for stat in ("entropy", "top1", "gap"):
    src[f"llm_{stat}"] = ([t[stat] for r in rows if r["id"] % 2 == 0 for t in r["tokens"]],
                          [t[stat] for r in rows if r["id"] % 2 == 1 for t in r["tokens"]])
nr = np.random.default_rng(34)
dist = canonical_distribution(2 / P["triple_17_19_97"].T, 16)
src["quantum_ae"] = (list(nr.choice(16, 600, p=dist / dist.sum())), list(nr.choice(16, 600, p=dist / dist.sum())))
src["rng"] = (list(nr.random(600)), list(nr.random(600)))
src["counter"] = ([i % 97 for i in range(600)], [i % 97 for i in range(600, 1200)])


def mi(xs, ys):
    n = len(xs)
    cx, cy, cxy = Counter(xs), Counter(ys), Counter(zip(xs, ys))
    return sum(c / n * math.log2((c / n) / (cx[x] / n * cy[y] / n)) for (x, y), c in cxy.items())


res = {}
for cname, parts in CONSTRUCTS.items():
    bits = len(parts) - 1
    zero, L2, deltas, _ = engine_model(parts)
    cs = {w: Construct(parts, w, "direct") for w in all_writes(bits)}
    p0 = cs[(0,) * bits].pattern()
    pin, car = zero.pinned, zero.carriers
    coord = [pin.index(i) if i in pin else len(pin) + car.index(i) - 1 for i in zero.written]
    tick_to_w = {predicted_tick(zero, L2, deltas, w): w for w in cs}
    r = dict(L=zero.L, write_bits=bits, zero_pattern=p0, written=[parts[i].name for i in zero.written],
             deltas={parts[i].name: deltas[i] for i in zero.written}, injective_ticks=len(tick_to_w) == 2 ** bits)
    outs = {}
    ctrl_rng = np.random.default_rng(36)
    for name, (cal, ho) in src.items():
        q = Quantizer(cal, bits)
        levels = [q.level(x) for x in ho]
        ws = [q.write_bits(x) for x in ho]
        a_ok = c_ok = e_ok = 0
        a_rel = 0
        ticks_out = []
        for lev, w in zip(levels, ws):
            c = cs[w]
            pat = c.pattern()
            g = tuple((gray(lev) >> k) & 1 for k in range(bits))
            in_order = tuple(pat[coord[k]] for k in range(bits))
            a_ok += in_order == g
            a_rel += tuple(x ^ y for x, y in zip(in_order, (p0[coord[k]] for k in range(bits)))) == g
            # E36c: predict tick and the full class word from data sheets only
            tp = predicted_tick(zero, L2, deltas, w)
            words = []
            for p, o0, i in zip(parts, zero.offsets, range(len(parts))):
                o = o0 + (w[zero.written.index(i)] * zero.h[i] if i in zero.written else 0)
                st = p.ticks.index((tp + o) % p.T)
                words.append(SHEET_WORDS[p.name][st])  # the part's certified class words (E31)
            c_ok += tp == c.ticks[0] and words == c.read(0)["words"]
            # E36e: control as a separate dimension
            cbit = int(ctrl_rng.integers(0, 2))
            tick = c.ticks[cbit]
            e_ok += tick_to_w.get(tick % L2) == w and int(tick >= L2) == cbit
            ticks_out.append(tp)
        n = len(ho)
        rho_gray = float(spearmanr(levels, ticks_out).correlation)
        outs[name] = dict(levels=levels, pats=[cs[w].pattern() for w in ws], gray=[gray(l) for l in levels])
        r[name] = dict(n=n, transfer_exact=a_ok, transfer_up_to_zero_pattern=a_rel, sheet_prediction_exact=c_ok,
                       control_recovered=e_ok, spearman_level_vs_tick_gray=rho_gray)
    # E36d
    llm = ["llm_entropy", "llm_top1", "llm_gap"]
    d_rows = {}
    for i, a in enumerate(llm):
        for b in llm[i + 1:]:
            mi_in, mi_out = mi(outs[a]["levels"], outs[b]["levels"]), mi(outs[a]["pats"], outs[b]["pats"])
            ham = all(sum(x != y for x, y in zip(pa, pb)) == bin(ga ^ gb).count("1")
                      for pa, pb, ga, gb in zip(outs[a]["pats"], outs[b]["pats"], outs[a]["gray"], outs[b]["gray"]))
            d_rows[f"{a}|{b}"] = dict(MI_before=mi_in, MI_after=mi_out, equal=abs(mi_in - mi_out) < 1e-12,
                                      hamming_equal=ham)
    r["relations"] = d_rows
    res[cname] = r
    print(cname, {k: v for k, v in r.items() if k not in ("deltas",)}, flush=True)

# ---------------- E36f (exploratory): shaping - can a construct make the output tick increasing in the input level?
# With plain binary coding, level -> bits -> tick = X0 + sum bit_k * Delta_(assigned part) mod L/2. The assignment of
# input bits to written parts is free; sort the Deltas and test the superincreasing, no-wrap condition exactly.
shape = dict(tested=0, monotone=0, examples=[])
rng2 = random.Random(3636)
for _ in range(5000):
    ps = rng2.sample(CAT, rng2.randint(3, 5))
    zero, L2, deltas, _ = engine_model(ps)
    shape["tested"] += 1
    d = sorted(deltas.items(), key=lambda kv: kv[1])
    order = [i for i, _ in d]
    vals = [v for _, v in d]
    x0 = zero.ticks[0] % L2
    ticks = [(x0 + sum(((lev >> k) & 1) * vals[k] for k in range(len(vals)))) % L2 for lev in range(2 ** len(vals))]
    if all(b > a for a, b in zip(ticks, ticks[1:])):
        shape["monotone"] += 1
        if len(shape["examples"]) < 8:
            shape["examples"].append(dict(parts=[p.name for p in ps], bit_to_part=[ps[i].name for i in order],
                                          deltas=vals, L2=L2, ticks=ticks))
# the same for C5 / C96 under the best assignment, Gray vs binary
for cname, parts in CONSTRUCTS.items():
    zero, L2, deltas, _ = engine_model(parts)
    d = sorted(deltas.values())
    x0 = zero.ticks[0] % L2
    nb = len(d)
    for code in ("binary", "gray"):
        enc = (lambda l: l) if code == "binary" else gray
        ticks = [(x0 + sum(((enc(l) >> k) & 1) * d[k] for k in range(nb))) % L2 for l in range(2 ** nb)]
        shape[f"{cname}_{code}_spearman"] = float(spearmanr(range(2 ** nb), ticks).correlation)
        shape[f"{cname}_{code}_monotone"] = all(b > a for a, b in zip(ticks, ticks[1:]))
print("E36f shaping:", {k: v for k, v in shape.items() if k != "examples"}, flush=True)

srcs = list(src)
v = {"E36a": all(res[c][s]["transfer_exact"] == res[c][s]["n"] for c in res for s in srcs),
     "E36b": b_ok == b_checked,
     "E36c": all(res[c][s]["sheet_prediction_exact"] == res[c][s]["n"] for c in res for s in srcs),
     "E36d": all(x["equal"] and x["hamming_equal"] for c in res for x in res[c]["relations"].values()),
     "E36e": all(res[c][s]["control_recovered"] == res[c][s]["n"] for c in res for s in srcs),
     "E36f": "exploratory"}
save("E36_before_after", __file__, dict(affine_law=dict(constructs=b_checked, holding=b_ok, failures=b_fail),
                                        constructs=res, shaping=shape, verdicts=v), t0)
