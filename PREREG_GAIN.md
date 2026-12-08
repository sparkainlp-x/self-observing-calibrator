# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only

# Preregistration — Gain sweep, v0.1.1

**Frozen before measurement, December 8, 2026. No bar in this file was fitted
to measured data. The v0.1.0 result (gain 0.5: mean var ratio 0.979) is the
control this sweep builds on, not a number this sweep re-fits.**

## Question

v0.1.0 found the loop stabilizes D by 2.1% (ratio 0.979) at gain 0.5 — below
the frozen bar of 0.975 (half the calibrator's 5% authority). Does higher gain
capture more of that authority, or does it chatter on observer noise and break
the loop?

## Design (unchanged from v0.1.0 except gain)

- Same toy (`calibrator.py` unmodified), same seeds {7, 21, 42, 3, 11, 13, 17,
  23, 29, 31}, same sigma sweep {0.00, 0.05, 0.10, 0.15, 0.20, 0.30, 0.40},
  same TRANSIENT/MEASURE (500/1500), same fine observer (sigma_obs = 0.02).
- Gains (frozen): {0.25, 0.5, 1.0, 2.0}. Gain 0.5 is re-run fresh as a
  regression check: its mean var ratio must reproduce the frozen v0.1.0 value
  0.978867043421522 within 1e-9, or the run stops and is investigated before
  any claim. (Correction, before judging: the prereg first wrote this value
  as 0.9789, the 4-decimal rounding of the exact frozen value; the gate fired
  on the rounding difference, 0.978867 vs 0.9789, and the run aborted before
  any verdict. The constant is now the exact value recomputed from the frozen
  v0.1.0 data files, which are unchanged. No verdict was influenced.)
- Targets D*(seed, sigma) are the frozen v0.1.0 Phase 1 reference
  (`results_reference.json`), loaded from disk, never re-measured.
- Per-run delta saturation saved: fraction of measure ticks with
  |delta| >= 0.05 - 1e-9.

## Metrics

- var(gain, sigma): 10-seed mean of per-run D variance, SELF-fine only.
- ratio(gain, sigma) = var(gain, sigma) / var(OBS-ONLY, sigma), with OBS
  variance from the frozen v0.1.0 reference.
- offset(gain, sigma): 10-seed mean of (mean D - D*).
- sat(gain): mean over sigma > 0 of the 10-seed mean saturation fraction.

## Claims (frozen bars)

- **G1 (primary) — some gain clears the bar.** min over gains of [mean over
  sigma > 0 of ratio(gain, sigma)] <= 0.975. Reasoning: the v0.1.0 bar was
  half the 5% authority; the sweep asks whether any gain captures that half.
- **G2 — doubling the gain helps.** mean ratio at gain 1.0 <= mean ratio at
  gain 0.5 (directional). Reasoning: at gain 0.5 a typical error (~0.02-0.05)
  maps to delta ~0.01-0.025, half the bound or less; gain 1.0 uses more of
  the authority when errors are real. The risk (observer noise also scales
  with gain) is exactly what the sweep adjudicates; the full shape is
  reported regardless.
- **G3 — the loop never destabilizes, at any gain.** For each gain in
  {0.25, 1.0, 2.0}: max over sigma > 0 of ratio(gain, sigma) <= 1.00.
  The chatter test: if high gain injects observer noise faster than it
  corrects real error, some sigma must break 1.00.
- **G4 — higher gain still holds the target.** For each gain in
  {0.25, 1.0, 2.0}: mean over sigma > 0 of |offset(gain, sigma)| <= 0.001.
  Reasoning: v0.1.0 held the target at 0.0001; ten times that allowance
  still keeps the loop an order of magnitude more precise than blind
  correction (+0.0025). If high gain distorts the thought upward, this fails.
- **G5 (design check) — saturation grows with gain.**
  sat(2.0) > sat(1.0) > sat(0.25). Higher gain uses the bound more often;
  the check proves the sweep actually varies the loop's authority.

## What the outcomes mean

- G1 PASS: the loop can clear the bar; the best gain is the new operating
  point, and the next question is whether the mechanism (coupling lever, finer
  observer) pushes it further.
- G1 FAIL with G2 PASS: more gain helps but not enough — the anchor is the
  bottleneck, not the gain. The coupling-lever experiment is next.
- G1 FAIL with G2 FAIL (ratio rises with gain): observer noise dominates;
  the loop's authority is capped by resolution, not by gain. The finer-
  observer experiment is next.
- G3 FAIL at gain 2.0: bang-bang chatter is real; gain has a ceiling.
- G4 FAIL at high gain: the loop starts distorting instead of holding.

## Limits (restated)

Same as v0.1.0: classical toy only; D is geometric overlap, not
consciousness; no claim about real minds, brains, or living organisms.
