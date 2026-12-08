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

## Files

- `CONCEPT.md` — the idea, its grounding, and its limits.
- `PREREG.md` — frozen claims and bars (written before measurement).
- `calibrator.py` — the toy (stdlib only). `tests_calibrator.py` — 8/8 pass.
- `run_calibrator.py` — two-phase runner: Phase 1 freezes the OBS-ONLY
  reference targets, Phase 2 tests against them, then judges C1–C6.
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
