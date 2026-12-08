# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Tests for the self-observing calibrator toy. Stdlib only.

Run: python3 tests_calibrator.py
"""
import math

from calibrator import (DELTA_MAX, QSTEP, quantize, run)

SEEDS = (7, 21, 42)


def test_determinism():
    for mode in ("OBS", "SELF", "CAL"):
        a = run(7, 0.30, mode, d_star=0.86)
        b = run(7, 0.30, mode, d_star=0.86)
        assert a["d_series"] == b["d_series"], mode
        assert a["deltas"] == b["deltas"], mode
    print("determinism OK")


def test_gain_zero_reproduces_obs():
    """SELF with gain 0 applies delta = 0 every tick, so it must reproduce
    OBS bit-for-bit (paired RNG streams)."""
    for sigma in (0.10, 0.30):
        a = run(21, sigma, "SELF", d_star=0.9, gain=0.0)
        b = run(21, sigma, "OBS")
        assert a["d_series"] == b["d_series"], sigma
        assert all(x == 0.0 for x in a["deltas"])
    print("gain-zero reproduces OBS OK")


def test_cal_delta_constant():
    r = run(7, 0.20, "CAL", d_star=0.9)
    assert all(x == DELTA_MAX for x in r["deltas"])
    print("CAL delta constant OK")


def test_self_delta_bounded():
    for sigma in (0.05, 0.20, 0.40):
        r = run(42, sigma, "SELF", d_star=0.9)
        assert all(-DELTA_MAX <= x <= DELTA_MAX for x in r["deltas"])
        assert any(x != 0.0 for x in r["deltas"]), "loop never acts"
    print("SELF delta bounded and acting OK")


def test_d_in_range():
    for mode in ("OBS", "SELF", "CAL"):
        r = run(7, 0.40, mode, d_star=0.8)
        assert all(-1.0 <= x <= 1.0 for x in r["d_series"])
    print("D in [-1, 1] OK")


def test_noiseless_settles():
    """At sigma = 0 the thought settles: variance ~ 0 and D0 high."""
    for seed in SEEDS:
        r = run(seed, 0.0, "OBS")
        assert r["var"] < 1e-4, (seed, r["var"])
        assert r["mean"] > 0.8, (seed, r["mean"])
    print("noiseless settles OK")


def test_quantize_levels():
    for x in (0.0, 0.03, 0.07, 0.5, 0.93, 1.0):
        q = quantize(x)
        assert abs(q / QSTEP - round(q / QSTEP)) < 1e-9
        assert 0.0 <= q <= 1.0
    assert quantize(0.06) == 0.0 or quantize(0.06) == 0.125  # nearest step
    print("quantize levels OK")


def test_coarse_differs_from_fine():
    """Coarse observation (quantized) must change the delta series vs fine,
    given the same seed/sigma/target."""
    a = run(7, 0.30, "SELF", d_star=0.86, observer="fine")
    b = run(7, 0.30, "SELF", d_star=0.86, observer="coarse")
    assert a["deltas"] != b["deltas"]
    print("coarse differs from fine OK")


def test_lever_coupling_gain_zero_reproduces_obs():
    """SELF with gain 0 and lever='coupling' applies delta = 0, so it must
    reproduce OBS bit-for-bit, like the anchor lever."""
    for sigma in (0.10, 0.30):
        a = run(21, sigma, "SELF", d_star=0.9, gain=0.0, lever="coupling")
        b = run(21, sigma, "OBS")
        assert a["d_series"] == b["d_series"], sigma
        assert all(x == 0.0 for x in a["deltas"])
    print("lever coupling gain-zero reproduces OBS OK")


def test_lever_both_deterministic_and_distinct():
    """BOTH lever is deterministic, and it must change the trajectory vs
    anchor-only (the coupling actually moves), given the same seed/sigma."""
    a = run(7, 0.30, "SELF", d_star=0.86, gain=4.0, lever="both")
    b = run(7, 0.30, "SELF", d_star=0.86, gain=4.0, lever="both")
    assert a["d_series"] == b["d_series"]
    assert a["deltas"] == b["deltas"]
    c = run(7, 0.30, "SELF", d_star=0.86, gain=4.0, lever="anchor")
    assert a["d_series"] != c["d_series"]
    print("lever both deterministic and distinct OK")


if __name__ == "__main__":
    test_determinism()
    test_gain_zero_reproduces_obs()
    test_cal_delta_constant()
    test_self_delta_bounded()
    test_d_in_range()
    test_noiseless_settles()
    test_quantize_levels()
    test_coarse_differs_from_fine()
    test_lever_coupling_gain_zero_reproduces_obs()
    test_lever_both_deterministic_and_distinct()
    print("10/10 tests pass")
