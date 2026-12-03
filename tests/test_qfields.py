"""Self-checks for lab/qfields.py (run before any Phase 6 experiment). Usage: python tests/test_qfields.py"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab.qcompile import simulate_qasm  # noqa
from lab.qfields import (distribution, hadamard_test_qasm, plane_field, run_ops, sample_noisy, spectral_qasm,  # noqa
                         spectrum_exact)


def test_convention_and_simulator_agree():
    rng = np.random.default_rng(0)
    for n in (3, 4, 5):
        f = 1 - 2 * rng.integers(0, 2, 2 ** n)
        q = spectral_qasm(f, "test")
        d, _ = distribution(q)
        d2, _ = simulate_qasm(q)  # the Phase 3 simulator executes the same text
        assert np.allclose(d, spectrum_exact(f), atol=1e-12) and np.allclose(d, d2, atol=1e-12)


def test_x_top_is_half_turn():
    f = plane_field(17, "class")
    n = 4
    from lab.qfields import FieldCircuit
    c = FieldCircuit(n)
    c.prepare(f)
    c.g(f"x q[{n - 1}];")
    st = run_ops(c.qasm("x", c.reg))[0][: 2 ** n] * 4
    assert np.allclose(st.real, np.roll(f, -8), atol=1e-12)


def test_hadamard_test_matches_overlap():
    for kind in ("hit", "class"):
        f = plane_field(17, kind)
        d, _ = distribution(hadamard_test_qasm(f, "t"))
        assert abs(d[0] - (1 + np.mean(f * np.roll(f, -8))) / 2) < 1e-12


def test_noise_zero_is_noiseless():
    f = plane_field(17, "hit")
    q = spectral_qasm(f, "t")
    c = sample_noisy(q, 20000, {"p1": 0, "p2": 0, "readout": 0}, np.random.default_rng(1))
    assert abs(c / 20000 - spectrum_exact(f)).sum() / 2 < 0.02


if __name__ == "__main__":
    for t in (test_convention_and_simulator_agree, test_x_top_is_half_turn, test_hadamard_test_matches_overlap,
              test_noise_zero_is_noiseless):
        t()
        print("ok", t.__name__)
