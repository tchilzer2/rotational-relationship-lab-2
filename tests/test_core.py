"""Self-checks: every fast method agrees with brute force. Run: python tests/test_core.py (or pytest)."""
import itertools
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab.core import (Plane, digits, full_reptend, hit_indicator, joint, joint_count_bruteforce,  # noqa: E402
                      order, pair_landscape, pair_landscape_fft, triple_landscape)


def test_known_values():
    assert list(np.nonzero(hit_indicator(7))[0]) == [2, 5]          # J({7}) = {2, 5}
    assert "".join(map(str, digits(7))) == "142857"
    assert joint([Plane(p) for p in (17, 19, 97, 193)]) == ([204, 492], 576)  # earlier-research node
    assert order(10, 31) == 15 and full_reptend(23) and not full_reptend(31)


def test_crt_equals_bruteforce():
    rng = random.Random(1)
    fr = [p for p in range(7, 120) if full_reptend(p)]
    for _ in range(60):
        ps = rng.sample(fr, rng.randint(1, 3))
        planes = [Plane(p, 10, rng.choice([1, -1]), rng.randrange(p - 1)) for p in ps]
        assert len(joint(planes)[0]) == joint_count_bruteforce(planes)


def test_pair_landscape():
    for p, q in [(7, 19), (17, 97), (23, 29), (19, 61)]:
        L = pair_landscape(p, q)
        assert np.array_equal(L, pair_landscape_fft(p, q))
        g = len(L)
        for k in range(g):
            assert L[k] == joint_count_bruteforce([Plane(p), Plane(q, dial=k)])


def test_triple_landscape():
    ps = (7, 19, 23)
    L = triple_landscape(ps)
    m3 = 22
    gp = math.gcd(math.lcm(6, 18), m3)
    for o2, o3 in itertools.product(range(18), range(gp)):
        assert L[o2, o3] == joint_count_bruteforce([Plane(7), Plane(19, dial=o2), Plane(23, dial=o3)])


def test_reduction_matches_bruteforce():
    from lab.landscape import Roster
    rng = random.Random(7)
    for _ in range(40):
        ps = rng.sample([5, 7, 11, 13, 17, 19, 23, 29, 31, 37], rng.randint(1, 3))
        planes = [(p, rng.choice([b for b in range(2, 13) if b % p]), rng.choice([1, -1])) for p in ps]
        ro = Roster(planes)
        dials = [rng.randrange(m) for m in ro.m]
        pl = [Plane(p, b, d, o) for (p, b, d), o in zip(planes, dials)]
        assert ro.N(dials) == joint_count_bruteforce(pl)


def test_resonance_law_pair():
    from lab.landscape import Roster, hit_spectrum
    ro = Roster([(7, 10, 1), (19, 10, 1)])
    G = np.stack(np.meshgrid(np.arange(6), np.arange(18), indexing="ij"), -1).reshape(-1, 2)
    N = ro.N_many(G).reshape(6, 18).astype(float)
    F = np.fft.fftn(N) / N.size
    i, j = np.indices((6, 18))
    pred = ro.T * hit_spectrum(7)[i] * hit_spectrum(19)[j] * (((i * 3 + j) % 18) == 0)
    assert np.abs(F - pred).max() < 1e-9


def test_compiler_matches_canonical():
    from lab.qcompile import canonical_distribution, compile_amplitude_estimation, simulate_qasm
    marked = [int(t) for t in np.nonzero(hit_indicator(17))[0]]
    dist, _ = simulate_qasm(compile_amplitude_estimation(marked, 4, 4, "test"))
    assert np.abs(dist - canonical_distribution(len(marked) / 16, 16)).max() < 1e-9


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("PASS", name)
