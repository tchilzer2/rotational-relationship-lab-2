"""E34 - input streams through the engine: Auxiliary Control isolation (E34a), lossless encoding of the three LLM
statistics (E34b), and source fingerprints (E34c, exploratory).

Constructs (scored mode "sequential", as defined in PREDICTIONS_PHASE5.md; mode "direct" reported alongside):
  C5  = inner_7_97_17, triple_17_19_97, quad_17_19_97_193, pair_7_19, inner5_17_19_61_97_181 (4 write bits),
  C96 = the nine certified nodes, 96 planes (8 write bits).
Sources: LLM per-token entropy, top-1 probability and logit gap (results/E34_llm_stats.jsonl; calibration = prompts with
even id, held out = odd id); simulated quantum amplitude-estimation outcomes (E35's exact distribution for the part
triple_17_19_97, seeded samples); a seeded uniform RNG; a deterministic counter. Each stream is quantized by quantile
bins fitted on its calibration half and Gray-coded into the construct's write bits.
Usage: python experiments/e34_streams.py
"""
import math
import random
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab.engine import Construct, all_writes, run_stream  # noqa
from lab.inputs import Quantizer, load_llm  # noqa
from lab.parts import catalog  # noqa
from lab.qcompile import canonical_distribution  # noqa
from lab.record import RESULTS, save  # noqa

t0 = time.time()
P = {p.name: p for p in catalog()}
CONSTRUCTS = {"C5": [P[n] for n in ("inner_7_97_17", "triple_17_19_97", "quad_17_19_97_193", "pair_7_19",
                                    "inner5_17_19_61_97_181")],
              "C96": [P[n] for n in ("7core", "17core", "23core", "7extended", "17extended", "23extended",
                                     "7core_7", "17core_7", "23shared_7")]}
rng = np.random.default_rng(34)

# ---------------- sources: (calibration values, held-out values) as ordered streams
rows = load_llm(RESULTS / "E34_llm_stats.jsonl")
src = {}
for stat in ("entropy", "top1", "gap"):
    cal = [t[stat] for r in rows if r["id"] % 2 == 0 for t in r["tokens"]]
    ho = [t[stat] for r in rows if r["id"] % 2 == 1 for t in r["tokens"]]
    src[f"llm_{stat}"] = (cal, ho)
T_trip = P["triple_17_19_97"]
a_q = 2 / T_trip.T  # Hit probability of the part over its own period (2 ticks of 288)
dist = canonical_distribution(a_q, 16)
src["quantum_ae"] = (list(rng.choice(16, 600, p=dist / dist.sum()) ),
                     list(rng.choice(16, 600, p=dist / dist.sum()) ))
src["rng"] = (list(rng.random(600)), list(rng.random(600)))
src["counter"] = ([i % 97 for i in range(600)], [i % 97 for i in range(600, 1200)])
n_ho = {k: len(v[1]) for k, v in src.items()}
print("sources", n_ho, flush=True)


def mi(xs, ys):
    n = len(xs)
    cx, cy, cxy = Counter(xs), Counter(ys), Counter(zip(xs, ys))
    return sum(c / n * math.log2((c / n) / (cx[x] / n * cy[y] / n)) for (x, y), c in cxy.items())


def H(xs):
    n = len(xs)
    return -sum(c / n * math.log2(c / n) for c in Counter(xs).values())


out = {}
for cname, parts in CONSTRUCTS.items():
    bits = len(parts) - 1
    for mode in ("sequential", "direct"):
        table = {}
        for w in all_writes(bits):
            c = Construct(parts, w, mode)
            assert c.N == 2
            table[c.pattern()] = w
        bijective = len(table) == 2 ** bits
        res = dict(bijective=bijective, L=Construct(parts, None, mode).L, write_bits=bits)
        streams = {}
        for name, (cal, ho) in src.items():
            q = Quantizer(cal, bits)
            ws = [q.write_bits(x) for x in ho]
            levels = [q.level(x) for x in ho]
            control = rng.integers(0, 2, len(ws))
            plain = run_stream(parts, ws, None, mode)
            ctl = run_stream(parts, ws, control, mode)
            iso = all(a["pattern"] == b["pattern"] for a, b in zip(plain, ctl))
            follows = all((b["carrier_bits"] != a["carrier_bits"]) == bool(ph) for a, b, ph in zip(plain, ctl, control))
            pats = [o["pattern"] for o in ctl]
            dec = [Quantizer.decode(table[p]) for p in pats] if bijective else None
            lossless = dec == levels if dec is not None else False
            streams[name] = pats
            # temporal fingerprints (E34c): Hamming distance between consecutive patterns, repeat rate, lag-1 MI
            hd = [sum(a != b for a, b in zip(x, y)) for x, y in zip(pats, pats[1:])]
            res[name] = dict(isolation=iso, carrier_follows_control=follows, lossless=lossless,
                             H_levels=H(levels), MI_out_levels=mi(pats, levels), n=len(pats),
                             mean_hamming_step=float(np.mean(hd)), repeat_rate=float(np.mean([h == 0 for h in hd])),
                             lag1_MI=mi(pats[:-1], pats[1:]), distinct_patterns=len(set(pats)))
        llm = [s for s in streams if s.startswith("llm_")]
        res["llm_pairwise"] = {f"{a}|{b}": dict(identical=streams[a] == streams[b], MI=mi(streams[a], streams[b]))
                               for i, a in enumerate(llm) for b in llm[i + 1:]}
        out[f"{cname}/{mode}"] = res
        print(cname, mode, {k: (v if not isinstance(v, dict) else {kk: (round(vv, 3) if isinstance(vv, float) else vv)
                                                                   for kk, vv in v.items()}) for k, v in res.items()},
              flush=True)

# E34c: classify sources from windows of 32 held-out steps by (mean Hamming step, repeat rate, lag-1 MI), nearest
# centroid trained on the first half of the windows, tested on the second half (C5, sequential).
parts = CONSTRUCTS["C5"]
feats = {}
for name, (cal, ho) in src.items():
    q = Quantizer(cal, 4)
    pats = [o["pattern"] for o in run_stream(parts, [q.write_bits(x) for x in ho], None, "sequential")]
    W = [pats[i:i + 32] for i in range(0, len(pats) - 31, 32)]
    f = []
    for w in W:
        hd = [sum(a != b for a, b in zip(x, y)) for x, y in zip(w, w[1:])]
        f.append([np.mean(hd), np.mean([h == 0 for h in hd]), mi(w[:-1], w[1:])])
    feats[name] = np.array(f)
names = list(feats)
cent = {n: feats[n][: len(feats[n]) // 2].mean(0) for n in names}
sd = np.vstack([feats[n] for n in names]).std(0) + 1e-9
correct = total = 0
confusion = {n: Counter() for n in names}
for n in names:
    for x in feats[n][len(feats[n]) // 2:]:
        guess = min(names, key=lambda k: np.sum(((x - cent[k]) / sd) ** 2))
        confusion[n][guess] += 1
        correct += guess == n
        total += 1
print("E34c window classification", correct, "/", total, flush=True)

S = out["C5/sequential"], out["C96/sequential"]
v_a = all(S_[k]["isolation"] and S_[k]["carrier_follows_control"] for S_ in S for k in src)
v_b = all(S_[k]["lossless"] for S_ in S for k in src) and not any(p["identical"] for S_ in S for p in S_["llm_pairwise"].values())
save("E34_streams", __file__, dict(sources={k: dict(calibration=len(v[0]), held_out=len(v[1])) for k, v in src.items()},
                                   results=out, fingerprint=dict(windows_correct=correct, windows=total,
                                                                 confusion={k: dict(v) for k, v in confusion.items()},
                                                                 centroids={k: v.tolist() for k, v in cent.items()}),
                                   verdicts={"E34a": v_a, "E34b": v_b, "E34c": "exploratory"}), t0)
