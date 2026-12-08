# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only

# Results — The self-observing calibrator, v0.1.0

Measured 2026-12-08 (~09:00 EST). Run time ~27 s, exit 0. Tests 8/8 pass
(`python3 tests_calibrator.py`). Two-phase protocol per PREREG.md: Phase 1
measured the OBS-ONLY reference D*(seed, sigma) for 10 seeds x 7 sigmas (70
runs) and froze it to disk; Phase 2 ran SELF-fine, SELF-coarse, and CAL-ONLY
against those frozen targets (210 runs). No frozen bar was moved.

**Score: 4/6 claims PASS.**

## Limits (restated)

Classical toy only. D is a geometric overlap measure of a phase pattern on a
ring, not consciousness or experience. "Thought" is the stored pattern;
"self-observation" is a noisy read of a scalar D; the "calibrator" is one
scalar delta in [-0.05, +0.05] scaling the anchor. No claim about real minds,
brains, or living organisms. A FAIL is a result about the toy.

## Per-sigma table (10-seed means)

| sigma | OBS var | SELF-f var | SELF-c var | CAL var | SELF-f off | CAL off | ratio f | ratio c |
|---|---|---|---|---|---|---|---|---|
| 0.05 | 0.00002 | 0.00002 | 0.00002 | 0.00002 | -0.0000 | +0.0011 | 0.985 | 1.029 |
| 0.10 | 0.00008 | 0.00008 | 0.00008 | 0.00008 | +0.0000 | +0.0013 | 0.985 | 1.007 |
| 0.15 | 0.00023 | 0.00023 | 0.00023 | 0.00021 | +0.0001 | +0.0017 | 0.982 | 0.975 |
| 0.20 | 0.00052 | 0.00051 | 0.00051 | 0.00048 | +0.0001 | +0.0021 | 0.978 | 0.970 |
| 0.30 | 0.00181 | 0.00176 | 0.00177 | 0.00170 | +0.0003 | +0.0035 | 0.972 | 0.975 |
| 0.40 | 0.00460 | 0.00447 | 0.00448 | 0.00436 | +0.0003 | +0.0055 | 0.971 | 0.972 |

D0 (noiseless, detuned, 10-seed mean) = 0.9836.

## Claims

- **C1 — FAIL.** Mean var ratio SELF-f/OBS = 0.979 (bar <= 0.975). The loop
  reduces variance by 2.1%, just short of the 2.5% bar (half the calibrator's
  5% authority). The ratio is below 1.00 at every sigma and improves with
  sigma (0.985 -> 0.971), so the direction is right and the size is measured,
  not zero — but the bar was set at half the authority and the loop captured
  less than half.
- **C2 — PASS.** |offset| SELF-f = 0.0001 vs CAL = 0.0025, gap 0.0024
  (bar >= 0.002). The loop holds the target; blind maximum correction does not.
- **C3 — PASS.** corr(delta, D* - D_obs) = 0.996 (bar >= 0.50). The protocol
  corrects in proportion to the observed error, not as a constant push.
- **C4 — PASS.** CAL offset = +0.0025 (bar >= +0.002). Blind maximum
  correction overshoots the achievable clarity at every sigma.
- **C5 — PASS.** Max var ratio = 0.985 (bar <= 1.00). The loop never
  destabilizes — not even at low sigma, where observer noise (0.02) exceeds
  the D fluctuation signal.
- **C6 — FAIL.** Mean var ratio SELF-c/OBS = 0.988 (bar <= 0.975). With a
  3-bit coarse observer the loop reduces variance by only 1.2%, about half
  the fine observer's effect — and at sigma 0.05 and 0.10 the coarse loop
  slightly *increases* variance (ratios 1.029, 1.007). Finite resolution costs
  about half the stabilization, and at low noise it costs all of it.

## Reading: the loop is real, precise, and weak

Three things are true at once, and the prereg keeps them separate:

1. **The loop stabilizes, a little.** Variance falls at every sigma under the
   fine observer (ratios 0.971-0.985). The effect is monotone in sigma: the
   noisier the thought, the more the loop helps. But 2.1% is below the frozen
   bar, and the bar was not moved to meet it. The calibrator at its defining
   bound (delta <= 5% on the anchor) is a weak lever: the anchor itself moves
   D only slightly, so modulating it can only do slightly.
2. **The loop's real advantage is precision, not strength.** Blind maximum
   correction reduces variance slightly *more* than the loop (CAL var is
   lowest at every sigma) — a stronger anchor is just stronger. What the loop
   alone does is hold the target: its mean offset is 0.0001, twenty-five
   times smaller than blind correction's +0.0025. Observation buys *where* D
   sits, not how steady it is. A correction without observation distorts the
   thought upward; the protocol holds it where it belongs.
3. **Resolution is the binding constraint.** The coarse observer halves the
   stabilization (1.2% vs 2.1%) and reverses it at low sigma. This is the
   same blindness the awareness work measured (a 3-bit observer blind over
   26.3% of the D-range), now showing up as a cost inside the loop: when the
   observer cannot resolve the error, the protocol corrects the wrong thing
   at the wrong time.

Delta saturation was checked in the design probe only (seed 7: 0-2% of ticks
saturated): the loop corrects proportionally, inside its bound, not by
slamming it. The full run's corr = 0.996 confirms the proportional response.

## What the idea becomes

The morning's sentence survives its first measurement, narrowed: the
calibrator step *is* a protocol that stabilizes thoughts — by a little, and
precisely. It holds the thought at its achievable clarity instead of inflating
it, and it does so only as well as the observer can resolve the error. The
next question is not whether the loop works but how much authority it needs:
a gain sweep, a stronger lever, or a finer observer.

## Proposed next experiments (NOT approved, each needs its own prereg)

- **Gain sweep:** gain in {0.25, 0.5, 1.0, 2.0} — does higher gain capture
  more of the 5% authority, or does it chatter on observer noise and break C5?
- **Stronger lever:** delta scaling the neighbor coupling kappa as well as the
  anchor — same bound, more authority. Does C1 clear 0.975 then?
- **Coarse-observer mechanism:** why does quantization cost half the effect —
  wrong-direction corrections, or delayed ones? Log the sign agreement between
  delta and the true error.
- **Longer windows:** MEASURE 5000 ticks — does the 2.1% hold, or does the
  loop's advantage compound over time?

## Files

- `PREREG.md` — frozen claims and bars (before measurement).
- `CONCEPT.md` — the morning's idea, with its grounding and limits.
- `calibrator.py` — the toy (stdlib only). `tests_calibrator.py` — 8/8.
- `run_calibrator.py` — two-phase runner + judge.
- `results_reference.json` — frozen Phase 1 D* values (70 runs).
- `results_calibrator_data.json` — per-run summaries, Phase 2 (210 runs).
- `results_calibrator_raw.txt` — console output of the run.
