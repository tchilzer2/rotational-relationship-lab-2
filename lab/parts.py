"""Phase 5 parts catalog: every certified two-state roster, with a data sheet.

A Part is a roster of planes (p, dial) in base 10 with exactly two admissible ticks a and a + T/2 (Theorem 2,
Thomas's, from the node research DOI 10.5281/zenodo.24639104). Every part is recomputed from scratch with the exact
generalized CRT and checked against its source record before it is used.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path

import numpy as np

from .core import Plane, class_bits, hit_indicator, joint_ticks, v2
from .nodes import certificate_clocks, certificate_nodes

RESULTS = Path(__file__).resolve().parents[1] / "results"


@dataclass
class Part:
    name: str
    planes: list  # [(p, dial)]
    source: str
    family: str
    nodes_used: list = field(default_factory=list)

    @cached_property
    def P(self) -> list[Plane]:
        return [Plane(p, 10, 1, d) for p, d in self.planes]

    @cached_property
    def m(self) -> list[int]:
        return [pl.m for pl in self.P]

    @cached_property
    def T(self) -> int:
        return math.lcm(*self.m)

    @cached_property
    def ticks(self) -> list[int]:
        tk, T = joint_ticks([np.nonzero(hit_indicator(p, 10, 3, 1, d))[0] for p, d in self.planes], self.m)
        return sorted(int(t) for t in tk)

    @property
    def N(self) -> int:
        return len(self.ticks)

    def class_word(self, t: int, offset: int = 0) -> str:
        """Class bits (6 | p + r) of every plane at tick t, with r = 10^(t + dial + offset) mod p (direct addressing)."""
        return "".join("1" if (p + pow(10, (t + d + offset) % m, p)) % 6 == 0 else "0"
                       for (p, d), m in zip(self.planes, self.m))

    @cached_property
    def flip_set(self) -> list[int]:
        return [i for i, m in enumerate(self.m) if v2(m) == v2(self.T)]

    def sheet(self) -> dict:
        a = self.ticks[0] if self.ticks else None
        return dict(name=self.name, family=self.family, source=self.source, nodes_used=self.nodes_used,
                    planes=[dict(p=p, dial=d, m=m, v2_m=v2(m), delta=delta(p), p_mod_4=p % 4)
                            for (p, d), m in zip(self.planes, self.m)],
                    size=len(self.planes), T=self.T, v2_T=v2(self.T), N=self.N, ticks=self.ticks,
                    class_words=[self.class_word(t) for t in self.ticks], flip_set=self.flip_set,
                    parity_readout=parity_readout(self.planes, self.T))


def delta(p: int) -> int:
    """Even-tick Hits minus odd-tick Hits of plane p at dial 0 (= -(3/p) h(-3p) for p = 1 mod 4, 0 otherwise; E18)."""
    h = hit_indicator(p, 10, 3, 1, 0)
    return int(h[0::2].sum() - h[1::2].sum())


def parity_readout(planes, L: int, offsets=None) -> int:
    """Even-minus-odd Hit count over L ticks, summed over planes: sum (L/m) * (-1)^dial * delta(p)."""
    offsets = offsets or [0] * len(planes)
    tot = 0
    for (p, d), o in zip(planes, offsets):
        m = Plane(p, 10, 1, 0).m
        tot += (L // m) * (-1) ** ((d + o) % 2) * delta(p)
    return tot


def catalog() -> list[Part]:
    parts: list[Part] = []
    cn = certificate_nodes()
    for name, (node, ticks, words) in cn.items():
        fam = "7-plane" if name.endswith("_7") else ("14-plane" if "extended" in name else "11-plane")
        parts.append(Part(name, [(p, 0) for p in node.primes], "certificate", fam, [name]))
    parts.append(Part("pair_7_19", [(7, 0), (19, 1)], "Phase 3 (only two-state pair below 10^6)", "small"))
    parts.append(Part("triple_17_19_97", [(17, 0), (19, 0), (97, 12)], "Phase 1 dial lock", "small"))
    parts.append(Part("quad_17_19_97_193", [(17, 0), (19, 0), (97, 0), (193, 0)], "node research (minimal 4-plane node)",
                      "small"))
    clock = certificate_clocks()[0]
    off = dict(zip(clock["nodes"], clock["offsets"]))
    parts.append(Part("inner_7_97_17", [(7, 0), (97, 0), (17, off["17core"])], "Phase 4 E28b (smallest inner node with 7)",
                      "inner", ["7core", "17core"]))
    # input from part 1 (Phase 4, E30): the minimal inner nodes, read as data
    e30 = json.loads((RESULTS.parent / "data" / "part1_E30_inner_nodes.json").read_text())
    for size in ("5", "6"):
        seen = set()
        for r in e30["by_size"][size]["rosters"]:
            if not r["minimal"]:
                continue
            key = tuple(sorted(p for p, _ in r["planes"]))
            if key in seen:
                continue
            seen.add(key)
            planes = [(p, off[nd]) for p, nd in r["planes"]]
            parts.append(Part(f"inner{size}_" + "_".join(map(str, key)), planes, f"Phase 4 E30 ({size}-plane minimal)",
                              "inner", sorted({nd for _, nd in r["planes"]})))
    return parts


def certificate_check(part: Part) -> bool | None:
    """Certified nodes: ticks and class words equal the certificate's. Other parts: None (checked against records)."""
    cn = certificate_nodes()
    if part.name not in cn:
        return None
    node, ticks, words = cn[part.name]
    return part.ticks == sorted(ticks) and [part.class_word(t) for t in part.ticks] == [words[ticks.index(t)] for t in part.ticks]
