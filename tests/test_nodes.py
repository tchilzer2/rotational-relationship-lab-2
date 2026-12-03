"""Self-checks for lab/nodes.py (Phase 4). Run: python tests/test_nodes.py (or pytest)."""
import itertools
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab.core import Plane, joint, joint_count_bruteforce, v2  # noqa: E402
from lab.nodes import (Node, certificate_clocks, certificate_nodes, couple, superpair_landscape,  # noqa: E402
                       union)


def test_certificates_reproduced():
    for name, (nd, ticks, words) in certificate_nodes().items():
        assert nd.ticks == sorted(ticks), name
        assert [nd.class_word(t) for t in ticks] == words, name
        assert ticks[1] - ticks[0] == nd.T // 2 or ticks[0] - ticks[1] == nd.T // 2


def test_clocks_reproduced():
    cn = {k: v[0] for k, v in certificate_nodes().items()}
    for c in certificate_clocks():
        ns = [cn[n] for n in c["nodes"]]
        t, T = couple(ns, c["offsets"])
        assert T == c["period"] and t == c["ticks"], c["name"]


def test_union_equals_node_merge_small():
    cn = {k: v[0] for k, v in certificate_nodes().items()}
    a, b = cn["7core_7"], cn["17core_7"]
    rng = random.Random(3)
    for k in [632, 3656] + [rng.randrange(6048) for _ in range(20)]:
        u = union([a, b], [0, k])
        assert len(joint(u.planes)[0]) == len(couple([a, b], [0, k])[0])


def test_bruteforce_small_nodes():
    assert joint([Plane(7), Plane(19, dial=1)])[0].__len__() == 2  # (7, 19) at relative dial 1
    nd = Node([17, 19, 97, 193])
    assert nd.ticks == [204, 492] and joint_count_bruteforce(nd.planes) == 2
    for d in range(0, 96, 7):
        nd = Node([17, 19, 97], [0, 0, d])
        assert nd.N == joint_count_bruteforce(nd.planes)


def test_coupling_law_on_random_two_state_pairs():
    """Two-state nodes from shifted copies of (17, 19, 97, 193) and (7, 19): N in {0, 2}, two working offsets."""
    A = Node([17, 19, 97, 193])
    B = Node([7, 19], [0, 1])
    land, g = superpair_landscape(A.ticks, A.T, B.ticks, B.T)
    assert sorted(land.values()) == [2, 2]
    for k in range(g):
        n = joint_count_bruteforce(union([A, B], [0, k]).planes)
        assert n == land.get(k, 0)


def test_nesting_law_small():
    outer = Node([17, 19, 97, 193])
    for idx in itertools.combinations(range(4), 3):
        inner = outer.sub(idx)
        if inner.N == 2 and outer.T % inner.T == 0:
            red = {t % inner.T for t in outer.ticks}
            assert (red == set(inner.ticks)) == (v2(outer.T) == v2(inner.T))


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("PASS", name)
