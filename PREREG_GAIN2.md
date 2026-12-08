# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only

# Preregistration — Extended gain sweep, v0.1.2

**Frozen before measurement, December 8, 2026. No bar in this file was fitted
to measured data. The v0.1.1 result (gains 0.25-2.0, best ratio 0.959 at
gain 2.0) is the control this sweep builds on. The gate constant below is the
exact full-precision value recomputed from the frozen v0.1.1 data files —
not a rounded printout (see the v0.1.1 gate correction).**

## Question

v0.1.1 found the variance ratio improves monotonically with gain and the best
gain tested is the highest one (2.0). The curve has not turned. Where does it
turn — does gain 4.0 keep helping, and does gain 8.0 saturate or break
(chatter on observer noise)?

## Design (unchanged from v0.1.1 except gains)

- Same toy (`calibrator.py` unmodified), same seeds {7, 21, 42, 3, 11, 13, 17,
  23, 29, 31}, same sigma sweep {0.00, 0.05, 0.10, 0.15, 0.20, 0.30, 0.40},
  same TRANSIENT/MEASURE (500/1500), same fine observer (sigma_obs = 0.02).
- Gains (frozen): {2.0 (control), 4.0, 8.0}. Gain 2.0 is re-run fresh as a
  regression check: its mean var ratio must reproduce the frozen v0.1.1 value
  0.9590731201295668 within 1e-9, or the run stops and is investigated before
  any claim.
- Targets D*(seed, sigma) are the frozen v0.1.0 Phase 1 reference
  (`results_reference.json`), loaded from disk, never re-measured.
- Per-run delta saturation saved, as in v0.1.1.

## Metrics

Same as v0.1.1: var(gain, sigma), ratio(gain, sigma) vs frozen OBS variance,
offset(gain, sigma), sat(gain). All means are 10-seed means; sweep means are
over sigma > 0.

## Claims (frozen bars)

- **H1 (primary) — the curve stops improving by gain 8.0.**
  mean ratio at gain 8.0 >= mean ratio at gain 4.0 - 0.002. Reasoning: the
  improvement steps so far were -0.009, -0.012, -0.008; a step smaller than
  0.002 is noise-level and means the gain curve has flattened (saturation or
  break). If 8.0 is much *better* than 4.0, this FAILs — the curve has not
  turned even at 8.0 and still higher gains are needed.
- **H2 — gain 4.0 still helps vs the best so far.**
  mean ratio at gain 4.0 <= mean ratio at gain 2.0 (0.9591, frozen v0.1.1).
  Directional. If this FAILs, the turn is at or below 4.0.
- **H3 — the loop never destabilizes, at 4.0 or 8.0.** For each gain in
  {4.0, 8.0}: max over sigma > 0 of ratio(gain, sigma) <= 1.00. At gain 8.0
  delta is essentially bang-bang on observer noise; if chatter injects
  variance faster than it corrects real error, some sigma must break 1.00 —
  most likely low sigma, where the signal is smaller than observer noise.
- **H4 — higher gain still holds the target.** For each gain in {4.0, 8.0}:
  mean over sigma > 0 of |offset(gain, sigma)| <= 0.001 (same bar as v0.1.1
  G4). If high gain distorts the thought upward, this fails.
- **H5 (design check) — saturation keeps growing.**
  sat(8.0) > sat(4.0) > sat(2.0) = 0.409 (frozen v0.1.1). Higher gain uses
  the bound more often.

## What the outcomes mean

- H2 PASS + H1 PASS: the turn sits between 4.0 and 8.0 (or at 4.0). Gain
  4.0 is the operating point; the mechanism question (coupling lever, finer
  observer) is next.
- H2 FAIL: the turn is at or below 4.0 — gain 2.0 was already near the best,
  and the v0.1.1 "best at the edge" reading was the curve flattening, not
  climbing.
- H1 FAIL: no turn by 8.0. The loop keeps gaining from authority alone; the
  next question is whether the bound itself (not the gain) is the limit.
- H3 FAIL at 8.0: bang-bang chatter is real; gain has a ceiling set by
  observer noise. H3 FAIL at 4.0: the ceiling is lower than the sweep
  suggested.

## Limits (restated)

Same as v0.1.0/v0.1.1: classical toy only; D is geometric overlap, not
consciousness; no claim about real minds, brains, or living organisms.
