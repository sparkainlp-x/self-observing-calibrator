# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only

# Results — Gain sweep, v0.1.1

Measured 2026-12-08 (~09:10 EST). Run time ~27 s, exit 0. Tests 8/8 pass
(`python3 tests_calibrator.py`, toy unmodified). SELF-fine at gains
{0.25, 0.5, 1.0, 2.0}, same 10 seeds and 7 sigmas as v0.1.0, targets D*
loaded from the frozen v0.1.0 Phase 1 reference (never re-measured).
280 runs.

**Score: 5/5 claims PASS.**

## A correction to the prereg (disclosed, before judging)

The prereg first wrote the regression-gate constant as 0.9789, the 4-decimal
rounding of the exact frozen v0.1.0 value. The gate (tolerance 1e-9) fired on
the rounding difference — 0.978867 vs 0.9789 — and the run aborted before any
verdict. The constant was corrected to the exact value recomputed from the
frozen v0.1.0 data files, 0.978867043421522, which are unchanged. The run was
re-done from scratch; the gate then passed. No verdict was influenced: the
aborted run judged nothing.

## Per-sigma var ratios SELF-fine/OBS (10-seed means)

| sigma | g=0.25 | g=0.5 | g=1.0 | g=2.0 |
|---|---|---|---|---|
| 0.05 | 0.993 | 0.985 | 0.972 | 0.958 |
| 0.10 | 0.993 | 0.985 | 0.972 | 0.961 |
| 0.15 | 0.991 | 0.982 | 0.968 | 0.958 |
| 0.20 | 0.989 | 0.978 | 0.964 | 0.956 |
| 0.30 | 0.984 | 0.972 | 0.962 | 0.958 |
| 0.40 | 0.981 | 0.971 | 0.966 | 0.964 |

Mean ratios: g=0.25: 0.988; g=0.5: 0.979; g=1.0: 0.967; g=2.0: 0.959.
Max ratios: g=0.25: 0.993; g=0.5: 0.985; g=1.0: 0.972; g=2.0: 0.964.
Mean |offset|: g=0.25: 0.0001; g=0.5: 0.0001; g=1.0: 0.0002; g=2.0: 0.0002.
Saturation (fraction of ticks at the bound): g=0.25: 0.002; g=0.5: 0.028;
g=1.0: 0.149; g=2.0: 0.409.

## Claims

- **G1 — PASS.** Best mean ratio 0.959 at gain 2.0 (bar <= 0.975). The loop
  clears the bar v0.1.0 missed. Higher gain captures more of the 5% authority.
- **G2 — PASS.** Ratio g=1.0 (0.967) beats g=0.5 (0.979). Doubling the gain
  helps, as reasoned.
- **G3 — PASS (all gains).** Max ratios 0.993 / 0.972 / 0.964 (bar <= 1.00).
  No chatter breakdown — not even at gain 2.0, where the loop sits at the
  bound 41% of the time. Observer noise does not eat the loop at any gain
  tested.
- **G4 — PASS (all gains).** Mean |offset| 0.0001-0.0002 (bar <= 0.001).
  Higher gain still holds the target precisely; no distortion, no overshoot
  toward blind correction's +0.0025.
- **G5 — PASS.** Saturation grows with gain: 0.002 -> 0.149 -> 0.409. The
  sweep genuinely varies the loop's authority, and the authority is what
  drives the improvement.

## Reading: gain is not the bottleneck — and the best gain is at the edge

The ratio improves monotonically with gain at every sigma (0.988 -> 0.979 ->
0.967 -> 0.959), with no chatter and no distortion anywhere. Two things
follow:

1. **The anchor is not the bottleneck either — at least not yet.** More gain
   keeps helping, so the loop was under-using its authority at 0.5, not
   capped by it. The improvement is diminishing, though: the steps are
   -0.009, -0.012, -0.008, and the per-sigma ratios at gain 2.0 flatten
   across sigma (0.956-0.964), suggesting the loop is approaching what the
   anchor lever can do.
2. **The best gain tested is the highest one.** The sweep's edge is gain 2.0,
   and the curve has not turned. The next measurement is one more point:
   gain 4.0 — does the ratio keep falling, flatten, or break (chatter)?
   That is the proposed next experiment, not run here.

The v0.1.0 story stands, strengthened: the loop is real, precise, and now
shown to clear its bar once it uses its authority. The coarse-observer limit
(C6 FAIL in v0.1.0) is untouched by this sweep — resolution, not gain, is
still the binding constraint on the fine/coarse gap.

## Limits (restated)

Same as v0.1.0: classical toy only; D is geometric overlap, not
consciousness; no claim about real minds, brains, or living organisms.

## Files (new in v0.1.1)

- `PREREG_GAIN.md` — frozen claims and bars (before measurement), including
  the disclosed gate-constant correction.
- `run_gain.py` — sweep runner + judge, with the regression gate.
- `results_gain.md` — this file.
- `results_gain_data.json` — per-run summaries (280 runs).
- `results_gain_raw.txt` — console output of the run (the aborted first
  attempt, which stopped at the gate before judging, is not kept as a result;
  this file is the complete successful run).
