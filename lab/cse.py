"""The Chilzer State Engine (CSE) toolkit: data sheets -> predicted outputs, without building the construct.

The CSE is the state engine of this lab (Phases 5-6): certified two-state parts (lab/parts.py) coupled by the coupling
law, written by direct addressing, read through two output channels, with the Auxiliary Control choosing the read
phase. Name, goal and Auxiliary Control: Thomas Michael Chilzer Jr.; Theorem 2, on which every role rests, is his.

Everything here uses only the parts' data sheets (period T, ticks a and a + T/2, certified class words) and the CRT:
  base offsets     the coupling law's working offsets for the all-zero write (part 0 at 0; part i at
                   k_i = (a_i - X_<i) mod gcd(T_i, L_<i));
  written parts    every part except the first carrier (v2(T_i) = v2(L)), each moved by h_i = gcd(T_i, lcm others)/2;
  time shifts      Delta_i = CRT(-h_i mod T_i/2; 0 mod T_j/2), the affine tick law (E36b);
  output           tick X(w) = X(0) + sum s_i Delta_i (mod L/2), the two ticks X and X + L/2, every part's state,
                   the pinned pattern and the class words of every plane.
See experiments/e41_cse.py for the check against lab/engine.Construct.
"""
from __future__ import annotations

import math

from .core import merge, v2
from .parts import Part


def _crt_two(states, period, part: Part, o: int):
    """Couple a two-tick construct (states mod period) with part at offset o; returns sorted ticks and period."""
    out = []
    for a in states:
        for x in part.ticks:
            r = merge(a, period, (x - o) % part.T, part.T)
            if r is not None:
                out.append(r)
    return sorted(out), math.lcm(period, part.T)


class CSE:
    def __init__(self, parts: list[Part]):
        self.parts = parts
        n = len(parts)
        Ts = [p.T for p in parts]
        self.L = math.lcm(*Ts)
        self.L2 = self.L // 2
        # base offsets (coupling law, all-zero write)
        states, period, offs = list(parts[0].ticks), parts[0].T, [0]
        for p in parts[1:]:
            g = math.gcd(p.T, period)
            o = (p.ticks[0] - states[0]) % g
            states, period = _crt_two(states, period, p, o)
            offs.append(o)
        self.base = offs
        self.X0 = states[0]
        top = v2(self.L)
        self.carriers = [i for i, T in enumerate(Ts) if v2(T) == top]
        self.pinned = [i for i in range(n) if i not in self.carriers]
        self.written = [i for i in range(n) if i != self.carriers[0]]
        self.h = [math.gcd(T, math.lcm(*[U for j, U in enumerate(Ts) if j != i])) // 2 for i, T in enumerate(Ts)]
        self.delta = {i: self._delta(i) for i in self.written}
        self.time_parts = [i for i in self.written if self.delta[i] != 0]

    def _delta(self, i):
        a, mod = 0, 1
        for j, p in enumerate(self.parts):
            r = (-self.h[i]) % (p.T // 2) if j == i else 0
            a = merge(a, mod, r, p.T // 2)
            mod = math.lcm(mod, p.T // 2)
        return a % mod

    def offsets(self, writes):
        o = list(self.base)
        for i, s in zip(self.written, writes):
            o[i] += s * self.h[i]
        return o

    def predict(self, writes, control: int = 0) -> dict:
        """Outputs for a write pattern (one bit per written part, in order) and an Auxiliary Control bit."""
        X = (self.X0 + sum(s * self.delta[i] for i, s in zip(self.written, writes))) % self.L2
        offs = self.offsets(writes)
        t = X + control * self.L2
        states = [p.ticks.index((t + o) % p.T) for p, o in zip(self.parts, offs)]
        s0 = [p.ticks.index((X + o) % p.T) for p, o in zip(self.parts, offs)]
        c = self.carriers
        pattern = tuple(s0[i] for i in self.pinned) + tuple(s0[j] ^ s0[c[0]] for j in c[1:])
        words = [p.class_word(t, o) for p, o in zip(self.parts, offs)]
        return dict(ticks=(X, X + self.L2), tick=t, states=states, pattern=pattern, words=words)

    def ordered_map(self, bits=None):
        """Shaping (E36f/E41b): input level -> output tick with plain binary coding, input bit k driving the time part
        with the k-th smallest Delta. Returns the list of ticks and whether it is strictly increasing."""
        tp = sorted(bits if bits is not None else self.time_parts, key=lambda i: self.delta[i])
        ticks = [(self.X0 + sum(((lev >> k) & 1) * self.delta[i] for k, i in enumerate(tp))) % self.L2
                 for lev in range(2 ** len(tp))]
        return ticks, all(b > a for a, b in zip(ticks, ticks[1:])), tp
