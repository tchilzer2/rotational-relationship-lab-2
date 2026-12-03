"""Phase 5 state engine: constructs of two-state parts, writes, roles, reads, the Auxiliary Control, and input streams.

Construct (PREDICTIONS_PHASE5.md definitions): part 0 sits at offset 0; part i couples to the construct built so far
at one of its two working offsets (coupling law, Phase 4): k_i when write bit s_i = 0, k_i + g_i/2 when s_i = 1, with
g_i = gcd(T_i, L_<i) and k_i = (a_i - X_<i) mod g_i (a_i, X_<i the smallest ticks). A part at offset o is in local tick
t + o. This is mode "sequential".
Mode "absolute" (exploratory comparison): every part keeps its all-zero-write offset, and write bit s_i adds
h_i = gcd(T_i, lcm of all other parts' periods) / 2 to part i's offset alone.

The Auxiliary Control (Thomas's idea) is a control bit per step choosing the read phase, tick X or X + L/2.
"""
from __future__ import annotations

import math
from functools import cached_property

import numpy as np

from .core import class_bits, hit_indicator, merge, v2
from .parts import Part, parity_readout


def _couple(states, period, part: Part, o: int):
    """Ticks t mod lcm with t in `states` (mod period) and t + o admissible for `part`."""
    T = part.T
    out = []
    for a in states:
        for x in part.ticks:
            r = merge(a, period, (x - o) % T, T)
            if r is not None:
                out.append(r)
    return sorted(out), math.lcm(period, T)


class Construct:
    def __init__(self, parts: list[Part], writes=None, mode: str = "sequential"):
        self.parts, self.mode = parts, mode
        n = len(parts)
        self.writes = tuple(writes) if writes is not None else (0,) * (n - 1)
        assert len(self.writes) == n - 1
        if mode == "sequential":
            self.offsets, self.ticks, self.L = self._build_sequential()
        elif mode in ("absolute", "direct"):
            base = Construct(parts, None, "sequential").offsets
            h_all = [math.gcd(p.T, math.lcm(*[q.T for j, q in enumerate(parts) if j != i])) // 2
                     for i, p in enumerate(parts)]
            if mode == "absolute":  # part 0 unwritten
                self.written = list(range(1, n))
            else:  # every part except the first carrier (found from the 2-adic ladder) is written
                top = v2(math.lcm(*[p.T for p in parts]))
                c0 = next(i for i, p in enumerate(parts) if v2(p.T) == top)
                self.written = [i for i in range(n) if i != c0]
            self.h = h_all
            shift = [0] * n
            for i, s in zip(self.written, self.writes):
                shift[i] = s * h_all[i]
            self.offsets = [o + d for o, d in zip(base, shift)]
            states, period = sorted((x - self.offsets[0]) % parts[0].T for x in parts[0].ticks), parts[0].T
            for p, o in zip(parts[1:], self.offsets[1:]):
                states, period = _couple(states, period, p, o)
            self.ticks, self.L = states, period
        else:
            raise ValueError(mode)

    def _build_sequential(self):
        p0 = self.parts[0]
        states, period, offsets = list(p0.ticks), p0.T, [0]
        self.g = [None]
        for p, s in zip(self.parts[1:], self.writes):
            g = math.gcd(p.T, period)
            k = (p.ticks[0] - states[0]) % g
            o = k + s * (g // 2)
            states, period = _couple(states, period, p, o)
            offsets.append(o)
            self.g.append(g)
        return offsets, states, period

    @property
    def N(self) -> int:
        return len(self.ticks)

    # -------------------------------------------------------------- reading
    def part_states(self, t: int) -> list[int]:
        """State bit of each part at construct tick t: 0 at its tick a, 1 at a + T/2."""
        return [p.ticks.index((t + o) % p.T) for p, o in zip(self.parts, self.offsets)]

    @cached_property
    def carriers(self) -> list[int]:
        s0, s1 = self.part_states(self.ticks[0]), self.part_states(self.ticks[1])
        return [i for i in range(len(self.parts)) if s0[i] != s1[i]]

    @cached_property
    def pinned(self) -> list[int]:
        return [i for i in range(len(self.parts)) if i not in self.carriers]

    def pattern(self) -> tuple[int, ...]:
        """The written content: pinned parts' states, then XOR relations of the other carriers to the first carrier."""
        s = self.part_states(self.ticks[0])
        c = self.carriers
        return tuple(s[i] for i in self.pinned) + tuple(s[j] ^ s[c[0]] for j in c[1:])

    def read(self, phase: int = 0) -> dict:
        """Read at tick X (phase 0) or X + L/2 (phase 1): the Auxiliary Control chooses the phase."""
        t = self.ticks[phase]
        s = self.part_states(t)
        return dict(tick=t, states=s, carrier_bits=[s[i] for i in self.carriers], pattern=self.pattern(),
                    words=[p.class_word(t, o) for p, o in zip(self.parts, self.offsets)])

    def parity_readout(self) -> int:
        planes, offs = [], []
        for p, o in zip(self.parts, self.offsets):
            planes += p.planes
            offs += [o] * len(p.planes)
        return parity_readout(planes, self.L, offs)

    def residue_profile(self, j: int) -> list[list[int]]:
        """Per plane: Hits over L ticks counted by tick residue mod 2^j (j <= v2(L))."""
        out = []
        q = 2 ** j
        for p, o in zip(self.parts, self.offsets):
            for (pr, d), m in zip(p.planes, p.m):
                h = hit_indicator(pr, 10, 3, 1, d + o)
                prof = np.zeros(q, np.int64)
                for r in range(q):
                    prof[r] = h[r::q].sum() if m % q == 0 else -1
                out.append([int(x * (self.L // m)) for x in prof])
        return out

    def brute_force_ticks(self, limit: int = 10 ** 7):
        """Every t in [0, L) where all planes Hit (only for L <= limit)."""
        if self.L > limit:
            return None
        ok = np.ones(self.L, bool)
        t = np.arange(self.L)
        for p, o in zip(self.parts, self.offsets):
            for (pr, d), m in zip(p.planes, p.m):
                ok &= hit_indicator(pr, 10, 3, 1, d + o)[t % m]
        return [int(x) for x in np.nonzero(ok)[0]]


def all_writes(n_bits: int):
    for k in range(2 ** n_bits):
        yield tuple((k >> i) & 1 for i in range(n_bits))


def run_stream(parts: list[Part], bit_stream, control=None, mode: str = "sequential") -> list[dict]:
    """The engine on an input stream: each step's write bits build the construct, read at the control's phase."""
    out, cache = [], {}
    for step, bits in enumerate(bit_stream):
        bits = tuple(bits)
        if bits not in cache:
            cache[bits] = Construct(parts, bits, mode)
        c = cache[bits]
        ph = 0 if control is None else int(control[step])
        r = c.read(ph)
        out.append(dict(pattern=r["pattern"], carrier_bits=tuple(r["carrier_bits"]), phase=ph))
    return out
