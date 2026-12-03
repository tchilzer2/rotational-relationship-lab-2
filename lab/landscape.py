"""Landscape theory: the private-prime reduction and the resonance law (Phase 3).

For a roster of planes with periods m_i, a prime is *shared* when it divides at least two periods.
s_i is the part of m_i built from shared primes, S = lcm(s_i), and A_i(c) is the number of Hits of plane i in one
period at ticks t = c (mod s_i).

Reduction (E13):  N(o) = sum_{y in Z_S} prod_i A_i((y + o_i) mod s_i).
Proof: T = S * prod_i P_i with P_i = m_i / s_i pairwise coprime and coprime to S (their primes are private). By the
CRT a tick t is a pair (y, z_1..z_k) with y in Z_S and z_i in Z_{P_i}; plane i only sees (y mod s_i, z_i), and summing
its Hit indicator over z_i gives the class count A_i. Planes therefore interact only through Z_S.

Resonance law (E14): with A_i-hat(g) = (1/s_i) sum_c A_i(c) e^{-2 pi i g c / s_i},
    N(o) = S * sum over g with sum_i g_i / s_i in Z of prod_i A_i-hat(g_i) e^{2 pi i g_i o_i / s_i}.
So the mean over dials is S prod(h_i / s_i) (the independence estimate) and the variance is
S^2 sum over nonzero resonant g of prod |A_i-hat(g_i)|^2, split here by the number of nonzero g_i (interaction order).
"""
from __future__ import annotations

import math
from functools import lru_cache

import numpy as np

from .core import factorize, hit_indicator, order


def fast_remainders(p: int, b: int = 10) -> np.ndarray:
    """b^t mod p for t in [0, ord_p(b)), by block doubling (int64 is safe for p < 3e9)."""
    m = order(b, p)
    r = np.empty(m, np.int64)
    r[0] = 1
    n = 1
    while n < m:
        k = min(n, m - n)
        r[n:n + k] = (r[:k] * pow(b, n, p)) % p
        n += k
    return r


def fast_hits(p: int, b: int = 10, h: int = 3) -> np.ndarray:
    r = fast_remainders(p, b)
    return ((p + r) % h) == 0


def shared_parts(periods: list[int]) -> tuple[list[int], int]:
    facs = [factorize(m) for m in periods]
    count: dict[int, int] = {}
    for f in facs:
        for q in f:
            count[q] = count.get(q, 0) + 1
    shared = {q for q, c in count.items() if c >= 2}
    s = [math.prod(q ** e for q, e in f.items() if q in shared) for f in facs]
    return s, math.lcm(*s) if s else 1


def class_counts(H: np.ndarray, s: int) -> np.ndarray:
    return np.bincount(np.nonzero(H)[0] % s, minlength=s).astype(np.int64)


class Roster:
    """A roster in reduced form. planes: list of (p, b, direction). Dials are applied at evaluation time."""

    def __init__(self, planes, h: int = 3, hits=None):
        self.planes = [(int(p), int(b), int(d)) for p, b, d in planes]
        self.H = hits or [hit_indicator(p, b, h, d) for p, b, d in self.planes]
        self.m = [len(x) for x in self.H]
        self.s, self.S = shared_parts(self.m)
        self.A = [class_counts(x, s) for x, s in zip(self.H, self.s)]
        self.T = math.lcm(*self.m)

    def N(self, dials) -> int:
        y = np.arange(self.S)
        prod = np.ones(self.S, dtype=object if self._big() else np.int64)
        for A, s, o in zip(self.A, self.s, dials):
            prod = prod * A[(y + o) % s]
        return int(prod.sum())

    def N_many(self, D: np.ndarray) -> np.ndarray:
        """N for many dial vectors at once (rows of D)."""
        y = np.arange(self.S)
        out = np.ones((len(D), self.S), np.float64)
        for i, (A, s) in enumerate(zip(self.A, self.s)):
            out *= A[(y[None, :] + D[:, i:i + 1]) % s]
        return np.rint(out.sum(1)).astype(np.int64)

    def _big(self) -> bool:
        return sum(math.log2(max(2, int(A.max()) + 1)) for A in self.A) + math.log2(self.S + 1) > 60

    def mean(self):
        from fractions import Fraction
        return Fraction(self.S) * math.prod(Fraction(int(A.sum()), s) for A, s in zip(self.A, self.s))

    def variance_by_order(self) -> dict[int, float]:
        """Exact variance over uniform dials, split by interaction order, by dynamic programming over Z_S."""
        k = len(self.A)
        dp = np.zeros((self.S, k + 1))
        dp[0, 0] = 1.0
        for A, s in zip(self.A, self.s):
            w = np.abs(np.fft.fft(A.astype(float)) / s) ** 2  # |A-hat(g)|^2 (sign convention irrelevant here)
            step = self.S // s
            new = np.zeros_like(dp)
            for g in range(s):
                if w[g] < 1e-30:
                    continue
                shifted = np.roll(dp, g * step, axis=0)
                if g == 0:
                    new += w[g] * shifted
                else:
                    new[:, 1:] += w[g] * shifted[:, :-1]
            dp = new
        return {j: float(self.S ** 2 * dp[0, j]) for j in range(2, k + 1)}


@lru_cache(maxsize=None)
def hit_spectrum(p: int, b: int = 10, h: int = 3, direction: int = 1) -> np.ndarray:
    H = hit_indicator(p, b, h, direction).astype(float)
    return np.fft.fft(H) / len(H)  # H-hat(f) with e^{-2 pi i f t / m}
