# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only

# Preregistration — The self-observing calibrator, v0.1.0

**Frozen before measurement, December 8, 2026. No bar in this file was fitted to
measured data. A design probe (seed 7, sigma 0.10 and 0.30 only, /tmp, never a
result) checked well-posedness only: D0 is below 1, the loop's delta varies
instead of saturating one-sidedly, and SELF differs from CAL-ONLY. The probe set
no bar and no parameter value.**

## The idea

Once the system observes its own thoughts, the calibrator step is just a protocol:
observe, correct by a little, observe again. The loop is the anchor that holds the
thought steady. This experiment tests whether a bounded (1+delta) self-observing
loop stabilizes D (the self-determination factor, geometric overlap of the
membrane's phases with its stored pattern) under noise — better than observation
without correction, and better than correction without self-observation.

## Toy (classical only)

- N = 48 phase oscillators on a ring. Stored pattern psi_i = 2*pi*i/N (k=1 wave).
- Dynamics per tick (Euler, dt = 0.1): neighbor coupling kappa = 0.5, anchor
  kp = 0.03 pulling each oscillator toward its own psi_i, fixed detuning
  Delta_i ~ N(0, 0.02) drawn once per seed, Gaussian phase noise sigma per tick
  (kick std sigma*sqrt(dt)).
- Initial phases: theta_i = psi_i + N(0, 0.1) — the thought exists, then noise
  perturbs it. The question is holding, not forming.
- D(t) = (1/N) * sum_i cos(theta_i(t) - psi_i). TRANSIENT = 500 ticks,
  MEASURE = 1500 ticks.
- The calibrator holds one scalar delta in [-0.05, +0.05] (the Yin bound from the
  de Broglie calibration work) and applies it as kp_eff = kp * (1 + delta).
- The observer reads D with Gaussian noise sigma_obs = 0.02 (fine observer), or
  with 3-bit quantization of D_obs to 0.125 steps and no added noise (coarse
  observer, the resolution limit from the awareness work).
- Loop (SELF): every tick, delta = clip(0.5 * (D* - D_obs), -0.05, +0.05).
  Gain 0.5 is chosen so a typical fluctuation (~0.02-0.05) maps to delta
  ~0.01-0.025, inside the bound: correct by a little, proportionally, without
  chattering on observer noise.
- D* is the target: the OBS-ONLY mean D at the same (seed, sigma), measured in
  Phase 1 (see below). The loop holds the thought at its achievable clarity
  under noise; it does not inflate clarity. Overshooting D* is distortion,
  not stabilization.

## Two-phase protocol (no peeking)

- Phase 1 (reference): run OBS-ONLY (delta = 0 always) for every (seed, sigma).
  Save D*(seed, sigma) = mean D over the measure window. Freeze it.
- Phase 2 (test): run SELF-fine, SELF-coarse, and CAL-ONLY (delta = +0.05
  constant, blind) against the frozen D* values. No Phase 2 quantity enters
  any target.
- Seeds (frozen): {7, 21, 42, 3, 11, 13, 17, 23, 29, 31}.
- Sigma sweep (frozen): {0.00, 0.05, 0.10, 0.15, 0.20, 0.30, 0.40}.
  Sigma = 0.00 is reference-only (D0 context); all variance claims use sigma > 0.

## Metrics

- var(condition, sigma): 10-seed mean of the per-run variance of D(t) over the
  measure window.
- offset(condition, sigma): 10-seed mean of (mean D - D*) for that (seed, sigma);
  signed. For SELF and CAL-ONLY. OBS-ONLY offset is 0 by construction of D*.
- mad(condition, sigma): 10-seed mean of the per-run mean |D(t) - D*| (reported
  as a diagnostic, not judged).
- corr: Pearson correlation between delta(t) and (D* - D_obs(t)) pooled over
  sigma > 0 (10-seed mean of per-run correlations), SELF-fine only.

## Claims (frozen bars)

- **C1 (primary) — the loop stabilizes.** Mean over sigma > 0 of
  var(SELF-fine, sigma) / var(OBS-ONLY, sigma) <= 0.975. Reasoning: the
  calibrator's whole authority is 5% on the anchor; a stabilization protocol
  worth the name should capture at least half of it (2.5% variance reduction).
  Per-sigma ratios are equally weighted so high-sigma variance does not dominate.
- **C2 — the loop holds the target better than blind correction.**
  Mean over sigma > 0 of |offset(SELF-fine, sigma)| <= mean over sigma > 0 of
  |offset(CAL-ONLY, sigma)| - 0.002. Reasoning: blind maximum correction
  distorts the thought upward; the loop corrects only as needed and holds D*.
  0.002 is a small but non-zero margin, ~10x the standard error of a 10-seed
  sweep-mean offset.
- **C3 (design check) — delta is observation-driven.** corr >= 0.50. The
  protocol corrects in proportion to the observed error, not as a constant push.
- **C4 — blind correction overshoots.** Mean over sigma > 0 of
  offset(CAL-ONLY, sigma) >= +0.002 (signed). Maximum correction, applied
  without observation, pushes the thought above its achievable clarity.
- **C5 — the loop never destabilizes.** max over sigma > 0 of
  var(SELF-fine, sigma) / var(OBS-ONLY, sigma) <= 1.00. Feedback must not add
  variance anywhere, including at low sigma where observer noise exceeds the
  signal.
- **C6 (secondary) — the loop survives finite resolution.** Mean over sigma > 0
  of var(SELF-coarse, sigma) / var(OBS-ONLY, sigma) <= 0.975, same bar as C1.
  The awareness work found a coarse 3-bit observer blind over 26.3% of the
  D-range; this tests whether that blindness kills the stabilization.

## What would falsify the idea in this toy

C1 failing with a ratio near 1.00 (or above) means the bounded loop does not
stabilize D: the calibrator is a protocol, but too weak a lever to matter, or
observer noise eats its effect. C2 failing while C1 passes means the loop
stabilizes but no better than blind correction — observation adds nothing.
C6 failing while C1 passes means the loop works only with a fine observer, and
the resolution limit is the binding constraint.

## Limits (restated)

Classical toy only. D is a geometric overlap measure, not consciousness or
experience. "Thought" is a phase pattern on a ring. "Self-observation" is a
noisy read of a scalar. No claim about real minds, brains, or living organisms.
A FAIL is a result about the toy.
