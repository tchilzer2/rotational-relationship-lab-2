"""Discovery engine v0 (Phase 3, E23): the executable part of the "AI discovery layer" from the QRRE conversation.

Loop: hypotheses -> executable predicates -> evaluation -> ledger entry (positive / negative / inconclusive, with
evidence) -> new hypotheses. Two generators:

1. Relation finder: for a per-plane quantity Q(p), search small-rational linear relations
   Q(p) = sum_k c_k F_k(p) with features from an invariant library, separately in each residue class of p (mod 24).
   Fit on a training range, require exact agreement on every training prime, then test on held-out primes.
   status: positive = exact on training and held-out; inconclusive = exact on training, fails held-out (or too few
   primes); negative = no exact relation on training.
2. Roster predicates: statements "for all rosters in a family, A <=> B", evaluated exhaustively on a range.

Nothing found here is a proof. Positive means "found by the engine, verified on the held-out range".
"""
from __future__ import annotations

import itertools
import json
import time
from fractions import Fraction
from pathlib import Path

import numpy as np


class Ledger:
    def __init__(self, path: Path):
        self.path = path
        self.entries: list[dict] = []

    def add(self, **e):
        e.setdefault("time", time.strftime("%Y-%m-%d %H:%M:%S"))
        self.entries.append(e)
        return e

    def write(self):
        self.path.write_text("\n".join(json.dumps(e, default=str) for e in self.entries) + "\n")


def find_relations(rows: list[dict], quantity: str, features: list[str], split: int, group=lambda p: p % 24,
                   max_den: int = 24, max_terms: int = 2, min_train: int = 8):
    """Search relations with at most max_terms features (plus nothing else), per residue class. Returns entries."""
    out = []
    for cls in sorted({group(r["p"]) for r in rows}):
        tr = [r for r in rows if group(r["p"]) == cls and r["p"] < split]
        te = [r for r in rows if group(r["p"]) == cls and r["p"] >= split]
        if len(tr) < min_train:
            out.append(dict(group=cls, status="inconclusive", reason="too few training primes", train=len(tr), test=len(te)))
            continue
        y = np.array([r[quantity] for r in tr], float)
        if not np.any(y):
            ok_te = all(r[quantity] == 0 for r in te)
            out.append(dict(group=cls, status="positive" if ok_te else "inconclusive", relation=f"{quantity} = 0",
                            train=len(tr), test=len(te), held_out_exact=sum(r[quantity] == 0 for r in te)))
            continue
        found = None
        for k in range(1, max_terms + 1):
            for combo in itertools.combinations(features, k):
                M = np.array([[r[f] for f in combo] for r in tr], float)
                coef = np.linalg.lstsq(M, y, rcond=None)[0]
                q = [Fraction(float(c)).limit_denominator(max_den) for c in coef]
                if any(c == 0 for c in q):
                    continue
                if all(sum(c * r[f] for c, f in zip(q, combo)) == r[quantity] for r in tr):
                    found = (combo, q)
                    break
            if found:
                break
        if not found:
            out.append(dict(group=cls, status="negative", reason=f"no exact relation with <= {max_terms} library terms",
                            train=len(tr), test=len(te)))
            continue
        combo, q = found
        held = [sum(c * r[f] for c, f in zip(q, combo)) == r[quantity] for r in te]
        rel = " + ".join(f"({c})*{f}" for c, f in zip(q, combo))
        out.append(dict(group=cls, status="positive" if te and all(held) else "inconclusive",
                        relation=f"{quantity} = {rel}", train=len(tr), test=len(te), held_out_exact=int(sum(held))))
    return out
