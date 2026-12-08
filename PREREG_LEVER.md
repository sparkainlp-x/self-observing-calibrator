# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only

# Preregistration — Coupling lever, v0.2.0

**Frozen before measurement, December 8, 2026. No bar in this file was fitted
to measured data. The v0.1.2 result (gain curve 0.25-8.0, best ratio 0.9559
at gain 4.0, ceiling ~0.955) is the control this experiment builds on. The
gate constant below is the exact full-precision value recomputed from the
frozen v0.1.2 data files.**

## Question

v0.1.2 found the gain curve flattens at ~0.955 and the 5% bound itself is
the limit — more gain cannot buy more stability. But the bound was applied
to one lever only (the anchor). Does applying the same delta to the neighbour
coupling as well — same bound, more authority — move the ceiling below 0.955?

## Design

- Toy: `calibrator.py` v0.2.0 adds a `lever` parameter; anchor-only behaviour
  is bit-identical to v0.1.x (verified by the regression gate below and by
  10/10 tests, including two new lever tests).
- Same seeds {7, 21, 42, 3, 11, 13, 17, 23, 29, 31}, same sigma sweep
  {0.00, 0.05, 0.10, 0.15, 0.20, 0.30, 0.40}, same TRANSIENT/MEASURE
  (500/1500), same fine observer (sigma_obs = 0.02), same gain 4.0 (the
  v0.1.2 operating point).
- Conditions (SELF-fine, gain 4.0):
  - **ANCHOR** (control): delta drives kp only — the v0.1.2 condition,
    re-run fresh as the regression gate.
  - **BOTH**: the same delta drives kp and kappa.
  - **COUPLING** (diagnostic): delta drives kappa only, kp fixed.
- Targets D*(seed, sigma) are the frozen v0.1.0 Phase 1 reference
  (`results_reference.json`), loaded from disk, never re-measured.
- Well-posedness probe (seed 7, sigma 0.10/0.30, before freezing): no
  collapse in any lever; all hold D near D*. No bar was fitted to it.

## Metrics

Same as v0.1.1/v0.1.2: var(lever, sigma), ratio(lever, sigma) vs frozen OBS
variance, offset(lever, sigma), sat(lever). All means are 10-seed means;
sweep means are over sigma > 0.

## Claims (frozen bars)

- **L1 (primary) — BOTH beats ANCHOR.** mean ratio BOTH <= mean ratio
  ANCHOR - 0.002. Reasoning: the coupling lever adds authority in the same
  direction (tightening the ring when it sags, loosening when it overshoots);
  the 0.002 margin is the same noise-level bar used in v0.1.2 H1 — a real
  improvement must exceed it. If BOTH fails to beat ANCHOR by 0.002, the
  ceiling is not a lever problem.
- **L2 — BOTH clears a new bar.** mean ratio BOTH <= 0.950. Reasoning: the
  v0.1.2 ceiling was 0.955; a stronger lever should push below it by at
  least 0.005.
- **L3 — the anchor is the essential lever.** mean ratio COUPLING >= mean
  ratio ANCHOR - 0.002. Reasoning: the anchor is what ties the ring to the
  pattern; coupling alone can only tighten the ring, not correct its drift
  from the pattern. If COUPLING beats ANCHOR, the mechanism reading is
  wrong.
- **L4 — BOTH never destabilizes.** max over sigma > 0 of ratio(BOTH,
  sigma) <= 1.00 (same bar as v0.1.1 G3 / v0.1.2 H3).
- **L5 — BOTH holds the target.** mean over sigma > 0 of |offset(BOTH,
  sigma)| <= 0.001 (same bar as v0.1.1 G4 / v0.1.2 H4).
- **L6 (shape) — the coupling lever helps most where the ring is coherent.**
  [ratio(BOTH, 0.05) - ratio(ANCHOR, 0.05)] <
  [ratio(BOTH, 0.40) - ratio(ANCHOR, 0.40)]. Reasoning: from v0.1.2, at
  sigma 0.40 gain did not matter at all — where noise tears the thought
  apart, tightening the ring cannot help; where the ring is coherent (low
  sigma), tightening should help most.

## What the outcomes mean

- L1 PASS + L2 PASS: the ceiling moves — the bound was a one-lever limit,
  not a law. The next question is whether a second delta (independent
  coupling correction) moves it further, or whether the observer is now the
  limit.
- L1 FAIL: the ceiling is not a lever problem. The anchor bound is not the
  binding constraint — the observer resolution or the geometry is. The
  coarse-observer mechanism experiment is next.
- L3 FAIL (COUPLING beats ANCHOR): the mechanism reading is wrong — the
  ring's own coherence, not the anchor's pull to the pattern, is what the
  loop was correcting. The concept note's mechanism section needs rewriting.
- L4 FAIL: the coupling lever destabilizes somewhere — tightening a drifting
  ring locks in the drift.
- L6 FAIL: the coupling lever helps uniformly, or most at high noise — the
  "coherent ring" reading of the lever is wrong.

## Limits (restated)

Same as v0.1.0/v0.1.1/v0.1.2: classical toy only; D is geometric overlap,
not consciousness; no claim about real minds, brains, or living organisms.
