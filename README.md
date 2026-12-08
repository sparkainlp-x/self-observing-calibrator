# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only

# Self-Observing Calibrator

Once you are the observer of your own thoughts, the calibrator step is just a
protocol — a mechanism that stabilizes thoughts.

This package tests that idea as a preregistered classical toy: a ring of 48
phase oscillators holds a stored pattern (the "thought"); noise perturbs it;
the observer reads its own D (the self-determination factor, geometric overlap
with the pattern); the calibrator applies one bounded scalar delta in
[-0.05, +0.05] as `kp_eff = kp * (1 + delta)`, every tick, in proportion to
the observed error. Three conditions: SELF (the loop), OBS-ONLY (observe,
never correct), CAL-ONLY (correct blindly at maximum, never observe).

## Headline result (v0.1.0, measured 2026-12-08, 4/6 claims PASS)

- The loop **stabilizes a little**: variance ratio 0.979 vs the frozen bar
  0.975 (C1 FAIL, close — 2.1% reduction, below 1.00 at every sigma).
- The loop's real advantage is **precision**: it holds the target with mean
  offset 0.0001, while blind maximum correction overshoots by +0.0025
  (C2 PASS, C4 PASS).
- Delta is **observation-driven** (corr 0.996, C3 PASS) and the loop **never
  destabilizes** anywhere (max ratio 0.985, C5 PASS).
- A **coarse 3-bit observer halves the effect** (ratio 0.988, C6 FAIL) and
  reverses it at low noise — finite resolution is the binding constraint.

Reading: the calibrator step *is* a protocol that stabilizes thoughts — by a
little, and precisely. It holds the thought at its achievable clarity instead
of inflating it, and only as well as the observer can resolve the error.

## Gain sweep (v0.1.1, measured 2026-12-08, 5/5 claims PASS)

Higher gain captures more of the 5% authority, with no chatter and no
distortion: mean var ratios 0.988 (g=0.25), 0.979 (g=0.5), 0.967 (g=1.0),
0.959 (g=2.0). The loop clears the v0.1.0 bar at gain 2.0, holds the target
at every gain (|offset| 0.0001-0.0002), and never destabilizes anywhere (max
ratio 0.964 at g=2.0, where it sits at the bound 41% of the time). The best
gain tested is the highest one — gain 4.0 is the proposed next point.

## Extended gain sweep (v0.1.2, measured 2026-12-08, 5/5 claims PASS)

The turn is found: mean var ratios 0.959 (g=2.0), 0.956 (g=4.0), 0.955
(g=8.0). Gain 4.0 is the operating point — gain 8.0 buys only another 0.0007.
The loop's benefit caps at ~4.5% variance reduction: the 5% bound itself is
the limit, not the gain. No chatter even at 83% saturation, target still held
to 0.0002, and at the highest noise the gain does not matter at all (0.964 at
every gain). Full curve now measured: 0.988 / 0.979 / 0.967 / 0.959 / 0.956 /
0.955 for gains 0.25 / 0.5 / 1.0 / 2.0 / 4.0 / 8.0.

## Coupling lever (v0.2.0, measured 2026-12-08, 5/6 claims PASS)

The ceiling was a one-lever limit. The same delta on anchor **and** coupling
stabilizes by 8.4% (ratio 0.916) against 4.4% for either lever alone (0.956 /
0.958) — the combined ratio equals the product of the individual ratios
(0.956 × 0.958 = 0.9158 ≈ 0.9159), the signature of two levers acting on
independent variance components. The levers split the job: the anchor
corrects drift (flat across noise), the coupling fights noise (helps most
where noise is worst, crossing the anchor at sigma 0.30). The one FAIL is
the finding: the coupling lever helps most at high noise, not low — the
prereg's prediction was wrong and the record keeps it wrong. Target still
held to 0.0003, never destabilizes anywhere.

## Files

- `CONCEPT.md` — the idea, its grounding, and its limits.
- `PREREG.md` — frozen claims and bars (written before measurement).
- `calibrator.py` — the toy (stdlib only). `tests_calibrator.py` — 8/8 pass.
- `run_calibrator.py` — two-phase runner: Phase 1 freezes the OBS-ONLY
  reference targets, Phase 2 tests against them, then judges C1–C6.
- `PREREG_GAIN.md`, `run_gain.py`, `results_gain.md` — the v0.1.1 gain sweep
  (gains 0.25/0.5/1.0/2.0, 5/5 claims PASS) with its regression gate.
- `PREREG_GAIN2.md`, `run_gain2.py`, `results_gain2.md` — the v0.1.2
  extended sweep (gains 2.0/4.0/8.0, 5/5 claims PASS): the turn is found,
  gain 4.0 is the operating point, ceiling ~0.955.
- `PREREG_LEVER.md`, `run_lever.py`, `results_lever.md` — the v0.2.0
  coupling lever (levers anchor/coupling/both at gain 4.0, 5/6 claims PASS):
  BOTH breaks the ceiling (0.916), levers split drift vs noise.
- `results_calibrator.md` — full results with the per-sigma table.
- `results_reference.json`, `results_calibrator_data.json`,
  `results_calibrator_raw.txt` — the frozen reference and the run data.

## Run it

```sh
python3 tests_calibrator.py   # 8/8 tests
python3 run_calibrator.py     # ~30 s; prints the scoreboard
```

## Limits

Classical toy only. D is a geometric overlap measure, not consciousness or
experience. No claim about real minds, brains, or living organisms.

## Links

- Concept and Zenodo references: see `CONCEPT.md`.
- Framework (research note + pilot protocol): https://zenodo.org/records/24784428
- Spark AI Matrix: https://zenodo.org/records/23644437
