# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Self-observing calibrator toy, v0.2.0.

A ring of N phase oscillators holds a stored pattern (the "thought").
D(t) is the geometric overlap of the phases with the pattern. Noise perturbs
the thought; the observer reads D (its own thought); the calibrator applies
one bounded scalar delta in [-0.05, +0.05] as kp_eff = kp * (1 + delta).

Modes:
  OBS  - delta = 0 always (observation without correction; Phase 1 reference).
  SELF - delta = clip(gain * (D* - D_obs), -0.05, +0.05) every tick.
  CAL  - delta = +0.05 constant (correction without self-observation).

Observers:
  fine   - D_obs = D + N(0, 0.02).
  coarse - D_obs = D quantized to 3-bit steps of 0.125, no added noise.

Levers (v0.2.0): delta drives the anchor (kp) by default. It can also drive
the neighbour coupling (kappa), or both with the same delta value.

Classical toy only. D is a geometric overlap measure, not consciousness.
Stdlib only. Deterministic per seed.
"""
import math
import random

N = 48
KAPPA = 0.5
KP = 0.03
DT = 0.1
TRANSIENT = 500
MEASURE = 1500
SIGMA_OBS = 0.02
GAIN = 0.5
DELTA_MAX = 0.05
QSTEP = 0.125


def quantize(x):
    """3-bit quantization of a D reading to QSTEP steps, clipped to [0, 1]."""
    q = round(x / QSTEP) * QSTEP
    return max(0.0, min(1.0, q))


def run(seed, sigma, mode, d_star=None, observer="fine", gain=GAIN,
        lever="anchor"):
    """One run. Returns mean/var/MAD of D over the measure window, the delta
    series, and (SELF only) the delta-vs-error correlation.

    The dynamics RNG stream is identical across modes for the same seed, so
    OBS / SELF / CAL comparisons are paired: same detuning, same init, same
    noise kicks. The observer RNG is a separate stream.
    lever: "anchor" (delta drives kp only, the v0.1.x behaviour),
    "coupling" (delta drives kappa only), "both" (same delta on kp and kappa).
    """
    rng = random.Random(seed * 1000 + 7)
    obs_rng = random.Random(seed * 1000 + 99)
    psi = [2.0 * math.pi * i / N for i in range(N)]
    det = [rng.gauss(0.0, 0.02) for _ in range(N)]
    th = [psi[i] + rng.gauss(0.0, 0.1) for i in range(N)]
    d_series = []
    deltas = []
    errs = []
    obs_series = []
    for t in range(TRANSIENT + MEASURE):
        d = sum(math.cos(th[i] - psi[i]) for i in range(N)) / N
        if mode == "SELF":
            if observer == "fine":
                d_obs = d + obs_rng.gauss(0.0, SIGMA_OBS)
            else:  # coarse
                d_obs = quantize(d)
            delta = max(-DELTA_MAX, min(DELTA_MAX, gain * (d_star - d_obs)))
        elif mode == "CAL":
            d_obs = d
            delta = DELTA_MAX
        else:  # OBS
            d_obs = d
            delta = 0.0
        kp_eff = KP * (1.0 + delta) if lever in ("anchor", "both") else KP
        kappa_eff = (KAPPA * (1.0 + delta)
                     if lever in ("coupling", "both") else KAPPA)
        if t >= TRANSIENT:
            d_series.append(d)
            deltas.append(delta)
            errs.append(d_star - d_obs if d_star is not None else 0.0)
            obs_series.append(d_obs)
        for i in range(N):
            drift = (det[i]
                     + kappa_eff * (math.sin(th[(i - 1) % N] - th[i])
                                + math.sin(th[(i + 1) % N] - th[i]))
                     + kp_eff * math.sin(psi[i] - th[i]))
            th[i] += DT * drift + sigma * math.sqrt(DT) * rng.gauss(0.0, 1.0)
    n = len(d_series)
    mean = sum(d_series) / n
    var = sum((x - mean) ** 2 for x in d_series) / n
    mad = (sum(abs(x - d_star) for x in d_series) / n
           if d_star is not None else None)
    corr = None
    if mode == "SELF":
        me = sum(errs) / n
        md = sum(deltas) / n
        num = sum((errs[k] - me) * (deltas[k] - md) for k in range(n))
        den = math.sqrt(sum((e - me) ** 2 for e in errs)
                        * sum((x - md) ** 2 for x in deltas))
        corr = num / den if den > 0 else 0.0
    return {"mean": mean, "var": var, "mad": mad, "deltas": deltas,
            "corr": corr, "d_series": d_series}
