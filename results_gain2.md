# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only

# Results — Extended gain sweep, v0.1.2

Measured 2026-12-08 (~09:20 EST). Run time ~23 s, exit 0. Tests 8/8 pass
(`python3 tests_calibrator.py`, toy unmodified). SELF-fine at gains
{2.0 (control), 4.0, 8.0}, same 10 seeds and 7 sigmas as v0.1.0/v0.1.1,
targets D* loaded from the frozen v0.1.0 Phase 1 reference (never
re-measured). 210 runs. The regression gate passed first time: the re-run
gain-2.0 mean ratio reproduced the frozen v0.1.1 value 0.9590731201295668
exactly (full-precision constant — the v0.1.1 rounding lesson applied).

**Score: 5/5 claims PASS.**

## Per-sigma var ratios SELF-fine/OBS (10-seed means)

| sigma | g=2.0 | g=4.0 | g=8.0 |
|---|---|---|---|
| 0.05 | 0.958 | 0.953 | 0.953 |
| 0.10 | 0.961 | 0.956 | 0.954 |
| 0.15 | 0.958 | 0.954 | 0.953 |
| 0.20 | 0.956 | 0.953 | 0.952 |
| 0.30 | 0.958 | 0.956 | 0.956 |
| 0.40 | 0.964 | 0.964 | 0.964 |

Mean ratios: g=2.0: 0.959; g=4.0: 0.956; g=8.0: 0.955.
Max ratios: g=2.0: 0.964; g=4.0: 0.964; g=8.0: 0.964.
Mean |offset|: 0.0002 at every gain.
Saturation (fraction of ticks at the bound): g=2.0: 0.409; g=4.0: 0.669;
g=8.0: 0.827.

## Claims

- **H1 — PASS.** Ratio 8.0 (0.955) vs 4.0 (0.956), diff -0.0007 (bar >=
  -0.002). The curve stops improving by gain 8.0.
- **H2 — PASS.** Ratio 4.0 (0.956) beats frozen 2.0 (0.959). Gain 4.0 still
  helps, a little.
- **H3 — PASS (both gains).** Max ratios 0.964 / 0.964 (bar <= 1.00). No
  chatter breakdown — not even at gain 8.0, where delta is at the bound 83%
  of the time and essentially bang-bang on observer noise.
- **H4 — PASS (both gains).** Mean |offset| 0.0002 (bar <= 0.001). The loop
  still holds the target precisely at high gain.
- **H5 — PASS.** Saturation grows: 0.409 -> 0.669 -> 0.827.

## Reading: the turn is found, and the lever has a ceiling

H1 and H2 together locate the turn: between gain 4.0 and 8.0 — effectively
at 4.0, since 8.0 buys only another 0.0007. **Gain 4.0 is the operating
point.** The full gain curve is now measured:

0.25: 0.988 — 0.5: 0.979 — 1.0: 0.967 — 2.0: 0.959 — 4.0: 0.956 — 8.0: 0.955.

Three details matter:

1. **The ceiling is ~4.5% variance reduction.** The loop's benefit caps at
   a ratio of ~0.955 no matter how hard it pushes. The anchor lever, at its
   5% bound, can do no more than this in this geometry. More gain cannot
   buy more stability — the bound itself is the limit, exactly as the H1
   FAIL branch of the prereg anticipated ("the next question is whether the
   bound itself, not the gain, is the limit"). It is the bound.
2. **At high noise the gain does not matter at all.** At sigma 0.40 the
   ratio is 0.964 at gains 2.0, 4.0, and 8.0 alike. Where the thought is
   noisiest, the loop's benefit is capped identically — the anchor cannot
   hold a wave that noise is tearing apart, whatever the gain.
3. **Bang-bang does not break the loop.** At gain 8.0 the correction is at
   the bound 83% of the time — driven mostly by observer noise — yet the
   loop never destabilizes anywhere and still holds the target to 0.0002.
   The protocol is robust to its own observer's noise, even in the extreme
   regime. That robustness is a result in itself: the loop fails gracefully,
   by flattening, not by breaking.

## What is next (proposed, not run)

The gain logic is now complete: the curve is measured from 0.25 to 8.0, the
turn is found, the ceiling is ~0.955. The remaining open threads, in value
order:

1. **Stronger lever (coupling):** delta scaling the neighbor coupling kappa
   as well as the anchor — same bound, more authority. Does the ceiling move
   below 0.955?
2. **Coarse-observer mechanism (v0.1.0 C6):** why does 3-bit quantization
   cost half the effect — wrong-direction corrections, or delayed ones? Log
   the sign agreement between delta and the true error.
3. **Finer observer:** sigma_obs below 0.02 — does the ceiling move, or is
   the anchor bound the limit regardless of resolution?

## Limits (restated)

Same as v0.1.0/v0.1.1: classical toy only; D is geometric overlap, not
consciousness; no claim about real minds, brains, or living organisms.

## Files (new in v0.1.2)

- `PREREG_GAIN2.md` — frozen claims and bars (before measurement).
- `run_gain2.py` — sweep runner + judge, with the regression gate on the
  exact full-precision frozen value.
- `results_gain2.md` — this file.
- `results_gain2_data.json` — per-run summaries (210 runs).
- `results_gain2_raw.txt` — console output of the run.
