"""Self-checks for the Phase 5 parts catalog and state engine. Usage: python tests/test_engine.py"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab.engine import Construct, all_writes, run_stream  # noqa
from lab.inputs import Quantizer, gray, ungray  # noqa
from lab.parts import catalog, certificate_check  # noqa

CAT = catalog()
P = {p.name: p for p in CAT}


def test_catalog():
    assert len(CAT) == 51 and all(p.N == 2 for p in CAT)
    assert all(certificate_check(p) for p in CAT if p.family in ("11-plane", "14-plane", "7-plane"))
    assert all(p.ticks[1] - p.ticks[0] == p.T // 2 for p in CAT)


def test_brute_force_and_two_states():
    rng = random.Random(1)
    small = [p for p in CAT if p.T <= 50000]
    for _ in range(40):
        ps = rng.sample(small, rng.randint(2, 3))
        for mode in ("sequential", "direct"):
            for w in all_writes(len(ps) - 1):
                c = Construct(ps, w, mode)
                assert c.N == 2
                bf = c.brute_force_ticks(2 * 10 ** 6)
                if bf is not None:
                    assert bf == c.ticks


def test_control_isolation_and_gray():
    ps = [P[n] for n in ("inner_7_97_17", "triple_17_19_97", "quad_17_19_97_193")]
    ws = [tuple((gray(k) >> i) & 1 for i in range(2)) for k in range(4)] * 3
    a = run_stream(ps, ws, None)
    b = run_stream(ps, ws, [1, 0, 1] * 4)
    assert all(x["pattern"] == y["pattern"] for x, y in zip(a, b))
    assert all(ungray(gray(k)) == k for k in range(1024))
    q = Quantizer(list(range(100)), 3)
    assert [Quantizer.decode(q.write_bits(x)) for x in (0, 50, 99)] == [q.level(0), q.level(50), q.level(99)]


def test_direct_identity_and_affine_tick():
    ps = [P[n] for n in ("inner_7_97_17", "triple_17_19_97", "quad_17_19_97_193", "pair_7_19", "inner5_17_19_61_97_181")]
    z = Construct(ps, (0,) * 4, "direct")
    L2 = z.L // 2
    d = {}
    for k, i in enumerate(z.written):
        u = tuple(int(j == k) for j in range(4))
        d[i] = (Construct(ps, u, "direct").ticks[0] - z.ticks[0]) % L2
        others = math.lcm(*[p.T for j, p in enumerate(ps) if j != i])
        assert (d[i] == 0) == (others % ps[i].T == 0)  # time channel: Delta_i = 0 iff T_i | lcm(others)
    for w in all_writes(4):
        c = Construct(ps, w, "direct")
        assert c.ticks[0] == (z.ticks[0] + sum(s * d[i] for i, s in zip(z.written, w))) % L2


if __name__ == "__main__":
    for f in (test_catalog, test_brute_force_and_two_states, test_control_isolation_and_gray,
              test_direct_identity_and_affine_tick):
        f()
        print("ok", f.__name__)
