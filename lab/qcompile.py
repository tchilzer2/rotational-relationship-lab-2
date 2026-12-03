"""Relationship compiler (Phase 3, E21): relationship description -> complete OpenQASM 2.0 amplitude-estimation program,
plus a small statevector simulator that executes the emitted QASM text gate by gate.

Scope: planes whose joint period is a power of 2 (for example p = 17 and p = 257 in base 10), so the uniform state over
one period is prepared exactly by Hadamards. The oracle is synthesized from the truth table of the target relation
(multi-controlled Z built from Toffoli ladders), which is exact but grows with the number of marked ticks; it is meant
for small demonstrations. Larger instances need a reversible modular-exponentiation oracle (cost estimates in E22).

Circuit (canonical amplitude estimation, Brassard-Hoyer-Mosca-Tapp 2002):
  A = H^n on the data register (uniform over ticks t in [0, 2^n)),
  Q = -A S0 A^-1 S_chi  (S_chi flips the sign of marked ticks, S0 flips the sign of |0..0>),
  phase estimation with m evaluation qubits (controlled Q^(2^j)), inverse QFT, measurement.
Only the sign-flip cores need the control qubit: the X and H conjugations cancel when the control is off. The global
-1 of Q becomes a Z on the control qubit.
"""
from __future__ import annotations

import math
import re

import numpy as np


class Circuit:
    def __init__(self, n_data: int, m_eval: int):
        self.n, self.m = n_data, m_eval
        self.n_anc = n_data - 1  # ladder ancillas for an (n_data + 1)-controlled Z
        self.N = n_data + m_eval + self.n_anc
        self.data = list(range(n_data))
        self.eval = list(range(n_data, n_data + m_eval))
        self.anc = list(range(n_data + m_eval, self.N))
        self.ops: list[str] = []

    def g(self, s: str):
        self.ops.append(s)

    def mcz(self, controls: list[int]):
        """Phase -1 on the state where every control is 1 (Toffoli ladder into ancillas, uncomputed)."""
        L = len(controls)
        if L == 1:
            self.g(f"z q[{controls[0]}];"); return
        if L == 2:
            self.g(f"cz q[{controls[0]}],q[{controls[1]}];"); return
        a = self.anc
        ladder = [f"ccx q[{controls[0]}],q[{controls[1]}],q[{a[0]}];"]
        for i in range(2, L - 1):
            ladder.append(f"ccx q[{controls[i]}],q[{a[i - 2]}],q[{a[i - 1]}];")
        self.ops += ladder
        self.g(f"cz q[{a[L - 3]}],q[{controls[L - 1]}];")
        self.ops += ladder[::-1]

    def controlled_Q(self, marked: list[int], ctrl: int):
        n = self.n
        prev = 0  # X-conjugation state: bits currently flipped
        for t in sorted(marked, key=lambda x: x ^ (x >> 1)):  # Gray order keeps X flips few
            want = (~t) & ((1 << n) - 1)  # flip the zero bits of t
            for b in range(n):
                if (prev ^ want) >> b & 1:
                    self.g(f"x q[{self.data[b]}];")
            prev = want
            self.mcz(self.data + [ctrl])
        for b in range(n):
            if prev >> b & 1:
                self.g(f"x q[{self.data[b]}];")
        for q in self.data:
            self.g(f"h q[{q}];")
        for q in self.data:
            self.g(f"x q[{q}];")
        self.mcz(self.data + [ctrl])
        for q in self.data:
            self.g(f"x q[{q}];")
        for q in self.data:
            self.g(f"h q[{q}];")
        self.g(f"z q[{ctrl}];")  # the global -1 of Q, controlled

    def inverse_qft(self):
        e, m = self.eval, self.m
        for i in range(m // 2):
            self.g(f"swap q[{e[i]}],q[{e[m - 1 - i]}];")
        for j in range(m):
            for k in range(j):
                self.g(f"cu1({-math.pi / 2 ** (j - k):.17g}) q[{e[k]}],q[{e[j]}];")
            self.g(f"h q[{e[j]}];")

    def qasm(self, comment: str) -> str:
        head = ["OPENQASM 2.0;", 'include "qelib1.inc";', *[f"// {c}" for c in comment.splitlines()],
                f"// qubits 0..{self.n - 1}: tick register; {self.n}..{self.n + self.m - 1}: evaluation register "
                f"(bit j = q[{self.n}+j]); the rest: ancillas (start and end in 0)",
                f"qreg q[{self.N}];", f"creg c[{self.m}];"]
        tail = [f"measure q[{q}] -> c[{j}];" for j, q in enumerate(self.eval)]
        return "\n".join(head + self.ops + tail) + "\n"


def compile_amplitude_estimation(marked: list[int], n_data: int, m_eval: int, comment: str) -> str:
    c = Circuit(n_data, m_eval)
    for q in c.data + c.eval:
        c.g(f"h q[{q}];")
    for j, e in enumerate(c.eval):
        for _ in range(2 ** j):
            c.controlled_Q(marked, e)
    c.inverse_qft()
    return c.qasm(comment)


# ---------------------------------------------------------------- simulator for the emitted QASM


def simulate_qasm(text: str) -> tuple[np.ndarray, int]:
    nq = int(re.search(r"qreg q\[(\d+)\]", text).group(1))
    psi = np.zeros(2 ** nq, complex)
    psi[0] = 1
    idx = np.arange(2 ** nq, dtype=np.int64)
    bit = lambda q: (idx >> q) & 1
    meas, gates = [], 0
    H = np.array([[1, 1], [1, -1]]) / math.sqrt(2)
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith(("//", "OPENQASM", "include", "qreg", "creg")):
            continue
        qs = [int(x) for x in re.findall(r"q\[(\d+)\]", line)]
        op = line.split()[0].split("(")[0]
        gates += op != "measure"
        if op == "h":
            q = qs[0]
            s = psi.reshape(-1, 2, 2 ** q)
            psi = np.einsum("ij,ajb->aib", H, s).reshape(-1)
        elif op == "x":
            psi = psi[idx ^ (1 << qs[0])]
        elif op == "z":
            psi = psi * (1 - 2 * bit(qs[0]))
        elif op == "cz":
            psi = psi * (1 - 2 * (bit(qs[0]) & bit(qs[1])))
        elif op == "ccx":
            psi = psi[idx ^ ((bit(qs[0]) & bit(qs[1])) << qs[2])]
        elif op == "swap":
            a, b = qs
            d = bit(a) ^ bit(b)
            psi = psi[idx ^ (d << a) ^ (d << b)]
        elif op == "cu1":
            lam = float(re.search(r"cu1\(([^)]+)\)", line).group(1))
            psi = psi * np.where(bit(qs[0]) & bit(qs[1]), np.exp(1j * lam), 1)
        elif op == "measure":
            meas.append(qs[0])
        else:
            raise ValueError(line)
    probs = np.abs(psi) ** 2
    y = np.zeros(len(idx), np.int64)
    for j, q in enumerate(meas):
        y |= bit(q) << j
    dist = np.bincount(y, weights=probs, minlength=2 ** len(meas))
    return dist, gates


def canonical_distribution(a: float, M: int) -> np.ndarray:
    theta = math.asin(math.sqrt(a)) / math.pi
    y = np.arange(M)

    def F(d):
        with np.errstate(divide="ignore", invalid="ignore"):
            s = np.sin(math.pi * d)
            return np.where(np.abs(s) < 1e-15, 1.0, (np.sin(M * math.pi * d) / (M * s)) ** 2)
    p = (F(y / M - theta) + F(y / M + theta)) / 2
    return p / p.sum()
