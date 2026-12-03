"""Nodes and constructs built from nodes (Phase 4).

A *node* is a roster of planes with dials. Its admissible ticks are the ticks mod T = lcm(periods) at which every
plane Hits (3 | p + r). A *two-state node* has exactly two admissible ticks; by Theorem 2 they are t0 and t0 + T/2.

Constructs:
* shift(offset): the node read with its local time running ahead by offset: tick t is admissible for the shifted node
  exactly when t + offset is admissible for the original (every plane's dial is raised by offset). This is the
  convention of the node certificates (full-reptend-node-constraints/verify/verify_nodes.py: phase = tick - offset).
* couple(nodes, offsets): the union roster. Its admissible ticks are found exactly by merging the nodes' tick sets
  with the generalized CRT, never by enumerating the joint period.
* super-plane view: a node seen as one clock of period T whose "Hits" are its admissible ticks.
* stagger: planes taken from several nodes and added one at a time.

Node data come from data/node_certificates (copied from full-reptend-node-constraints, same author, CC BY 4.0).
"""
from __future__ import annotations

import json
import math
from functools import cached_property
from pathlib import Path

import numpy as np

from .core import Plane, joint, joint_ticks, v2

ROOT = Path(__file__).resolve().parents[1]
CERTS = ROOT / "data" / "node_certificates"


class Node:
    def __init__(self, primes, dials=None, b: int = 10, name: str = ""):
        self.primes = [int(p) for p in primes]
        self.dials = [0] * len(self.primes) if dials is None else [int(d) for d in dials]
        self.b = b
        self.name = name
        self.planes = [Plane(p, b, 1, d) for p, d in zip(self.primes, self.dials)]
        self.m = [pl.m for pl in self.planes]
        self.T = math.lcm(*self.m)

    def __len__(self):
        return len(self.primes)

    def __repr__(self):
        return f"Node({self.name or self.primes}, T={self.T}, N={self.N})"

    @cached_property
    def ticks(self) -> list[int]:
        t, T = joint(self.planes)
        assert T == self.T
        return t

    @property
    def N(self) -> int:
        return len(self.ticks)

    @property
    def flip_set(self) -> list[int]:
        """Indices of the planes whose class bit flips under t -> t + T/2 (Theorem 2: v2(m) = v2(T))."""
        e = v2(self.T)
        return [i for i, m in enumerate(self.m) if v2(m) == e]

    def class_word(self, t: int) -> str:
        out = []
        for pl in self.planes:
            r = pl.remainder(t)
            assert (pl.p + r) % 3 == 0, "class word asked at a non-admissible tick"
            out.append("1" if (pl.p + r) % 6 == 0 else "0")
        return "".join(out)

    def shift(self, offset: int, name: str | None = None) -> "Node":
        return Node(self.primes, [d + offset for d in self.dials], self.b, name or f"{self.name}+{offset}")

    def sub(self, idx, name: str | None = None) -> "Node":
        idx = list(idx)
        return Node([self.primes[i] for i in idx], [self.dials[i] for i in idx], self.b,
                    name or f"{self.name}[{','.join(map(str, idx))}]")


def union(nodes, offsets=None, name: str = "") -> Node:
    """The plain union roster of several nodes, each shifted by its offset (planes kept, in order)."""
    offsets = offsets or [0] * len(nodes)
    primes, dials = [], []
    for nd, o in zip(nodes, offsets):
        primes += nd.primes
        dials += [d + o for d in nd.dials]
    return Node(primes, dials, nodes[0].b, name)


def couple(nodes, offsets) -> tuple[list[int], int]:
    """Admissible ticks of the coupled construct (exact CRT merge of the nodes' own tick sets)."""
    phases = [[(t - o) % nd.T for t in nd.ticks] for nd, o in zip(nodes, offsets)]
    return joint_ticks(phases, [nd.T for nd in nodes])


def couple_sets(tick_sets, periods, offsets) -> tuple[list[int], int]:
    phases = [[(t - o) % T for t in ts] for ts, T, o in zip(tick_sets, periods, offsets)]
    return joint_ticks(phases, list(periods))


def superpair_landscape(ta, Ta, tb, Tb) -> tuple[dict[int, int], int]:
    """Exact landscape of two clocks with admissible tick sets ta (period Ta) and tb (period Tb), when the second gets
    offset k (mod g = gcd(Ta, Tb)) and the first offset 0. The second clock's ticks become x - k, so a pair (a, x)
    meets (at exactly one tick of the joint period, by the CRT) when a == x - k (mod g).
    Returns ({k: N(k)} for every k with N(k) > 0, g). Every k not listed has N(k) = 0."""
    g = math.gcd(Ta, Tb)
    out: dict[int, int] = {}
    for a in ta:
        for x in tb:
            k = (x - a) % g
            out[k] = out.get(k, 0) + 1
    return out, g


def fold_signal(ticks_vals, g) -> dict[int, int]:
    """Sum a sparse signal {tick: value} over residue classes mod g (zeros dropped)."""
    out: dict[int, int] = {}
    for t, v in ticks_vals.items():
        out[t % g] = out.get(t % g, 0) + v
    return {c: v for c, v in out.items() if v}


def sparse_probe(sa: dict, Ta: int, sb: dict, Tb: int) -> dict[int, int]:
    """C(k) = sum over the joint period of X_A(t) X_B(t + k) for sparse signals, exactly: sum_c A_c B_{c+k} with the
    signals folded mod g = gcd(Ta, Tb). Returns the nonzero values only."""
    g = math.gcd(Ta, Tb)
    A, B = fold_signal(sa, g), fold_signal(sb, g)
    out: dict[int, int] = {}
    for c, va in A.items():
        for d, vb in B.items():
            k = (d - c) % g
            out[k] = out.get(k, 0) + va * vb
    return {k: v for k, v in out.items() if v}


# ---------------------------------------------------------------- certificates


def _load(name):
    return json.loads((CERTS / name).read_text())


def certificate_nodes() -> dict[str, tuple[Node, list[int], list[str]]]:
    """name -> (Node at zero dials, certified ticks, certified class words)."""
    out = {}
    three = _load("Three-Node-Verification.json")
    for name, d in three["nodes"].items():
        out[name] = (Node(d["primes"], name=name), [r["tick"] for r in d["rows"]], [r["bits"] for r in d["rows"]])
    seven = _load("Seven-Plane-Verification.json")
    for name, d in seven["seven_builds"].items():
        nm = name + "_7"
        out[nm] = (Node(d["primes"], name=nm), [r["tick"] for r in d["rows"]], [r["bits"] for r in d["rows"]])
    return out


def certificate_clocks() -> list[dict]:
    """Coupled clocks recorded in the certificates: node names, offsets, certified period and ticks."""
    three = _load("Three-Node-Verification.json")
    out = []
    for kind, names in (("core", ["7core", "17core", "23core"]), ("extended", ["7extended", "17extended", "23extended"])):
        c = three["three_node_clocks"][kind]
        out.append(dict(name=f"three_{kind}", nodes=names, offsets=c["offsets"], period=c["aligned"]["period"],
                        ticks=sorted(s["tick"] for s in c["aligned"]["states"]),
                        zero_offset_states=len(c["zero_offset"]["states"])))
    seven = _load("Seven-Plane-Verification.json")
    c = seven["shared_seven_clocks"]
    out.append(dict(name="shared_seven", nodes=["7core_7", "17core_7", "23shared_7"], offsets=c["offsets"],
                    period=c["period"], ticks=sorted(r["tick"] for r in c["rows"]), zero_offset_states=None))
    return out
