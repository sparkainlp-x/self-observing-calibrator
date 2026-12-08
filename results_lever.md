# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only

# Results — Coupling lever, v0.2.0

Measured 2026-12-08 (~09:30 EST). Run time ~21 s, exit 0. Tests 10/10 pass
(`python3 tests_calibrator.py`, toy extended with the lever parameter;
anchor-only behaviour bit-identical to v0.1.x). SELF-fine at gain 4.0
(the v0.1.2 operating point), levers {anchor, coupling, both}, same 10 seeds
and 7 sigmas, targets D* from the frozen v0.1.0 Phase 1 reference (never
re-measured). 210 runs. The regression gate passed first time: the re-run
anchor ratio reproduced the frozen v0.1.2 value 0.9558675706021177 exactly.

**Score: 5/6 claims PASS. The one FAIL is the finding.**

## Per-sigma var ratios SELF-fine/OBS (10-seed means)

| sigma | anchor | coupling | both |
|---|---|---|---|
| 0.05 | 0.953 | 0.975 | 0.930 |
| 0.10 | 0.956 | 0.971 | 0.928 |
| 0.15 | 0.954 | 0.962 | 0.918 |
| 0.20 | 0.953 | 0.954 | 0.910 |
| 0.30 | 0.956 | 0.945 | 0.903 |
| 0.40 | 0.964 | 0.940 | 0.905 |

Mean ratios: anchor 0.956; coupling 0.958; both 0.916.
Max ratios: anchor 0.964; coupling 0.975; both 0.930.
Mean |offset|: anchor 0.0002; coupling 0.0001; both 0.0003.
Saturation: anchor 0.669; coupling 0.668; both 0.665 (same delta drives
every lever, so saturation is the same by construction).

## Claims

- **L1 — PASS, by 20x the margin.** BOTH 0.916 vs ANCHOR 0.956, diff
  -0.0400 (bar <= -0.002). The ceiling moves — and moves a lot.
- **L2 — PASS.** BOTH 0.916 <= 0.950. The new bar is cleared easily.
- **L3 — PASS, narrowly.** COUPLING 0.958 vs ANCHOR 0.956, diff +0.0019
  (bar >= -0.002). Coupling alone does not beat anchor — but only just.
  Note the near-equality: each lever alone gives ~4.4% reduction, while
  together they give 8.4%. The levers are complementary, not redundant —
  and the combination is multiplicative, not superadditive: 0.956 x 0.958
  = 0.9158, against 0.9159 measured (see Reading).
- **L4 — PASS.** BOTH max ratio 0.930 (bar <= 1.00). No destabilization
  anywhere.
- **L5 — PASS.** BOTH mean |offset| 0.0003 (bar <= 0.001). The target is
  still held precisely.
- **L6 — FAIL, and the failure is the mechanism.** Gap (BOTH minus ANCHOR)
  at sigma 0.05 is -0.0228; at sigma 0.40 it is -0.0586. The coupling lever
  helps most where noise is worst — the opposite of the prereg's reasoned
  prediction. The prediction was wrong; the data is not.

## Reading: the ceiling was a one-lever limit, and the levers split the job

The v0.1.2 ceiling (~0.955) is broken. One delta on two levers stabilizes
the thought by 8.4%, nearly double the anchor alone. The mechanism is now
legible from the per-sigma shapes:

- **The anchor is a drift-corrector.** Its ratio is flat across sigma
  (~0.953-0.964): it pulls the thought back to the pattern, and that job
  does not depend on how noisy the thought is.
- **The coupling is a noise-fighter.** Its ratio improves steadily with
  sigma (0.975 -> 0.940), crossing the anchor at sigma 0.30. Where noise
  tears the ring apart, tightening the ring helps most; where the ring is
  already coherent (low sigma), tightening adds little — it is already tight.
- **Together they are independent, not superadditive.** (Correction,
  2026-12-08: the first version of this file called the combination
  superadditive. That is wrong: 4.4% + 4.4% would be 8.8%, and the measured
  8.4% is below that. The correct statement is multiplicative: the combined
  ratio 0.9159 equals the product of the individual ratios, 0.956 x 0.958
  = 0.9158, to within ±0.001 at every sigma. Each lever removes its own
  component of the variance — drift for the anchor, spread for the coupling
  — and the components are independent.) The anchor holds the pattern while
  the coupling holds the ring together against noise.

The L6 failure corrects the prereg's reasoning in the open: the coupling
lever does not help most where the ring is coherent — it helps most where
the ring is falling apart. The bar was not moved; the prediction was wrong
and the record keeps it wrong.

## What is next (proposed, not run)

The lever logic is now measured: one delta, two levers, ceiling 0.916. The
remaining open threads, in value order:

1. **Independent coupling delta:** a second delta, computed from the ring's
   own coherence (r) rather than the pattern error — does the ceiling move
   below 0.916, or is the shared delta already doing the work?
2. **Coarse-observer mechanism (v0.1.0 C6):** why does 3-bit quantization
   cost half the effect — wrong-direction corrections, or delayed ones? Log
   the sign agreement between delta and the true error, now at gain 4.0
   with BOTH levers.
3. **Finer observer:** sigma_obs below 0.02 — does the ceiling move, or is
   the bound the limit regardless of resolution?

## Limits (restated)

Same as v0.1.0/v0.1.1/v0.1.2: classical toy only; D is geometric overlap,
not consciousness; no claim about real minds, brains, or living organisms.

## Files (new in v0.2.0)

- `PREREG_LEVER.md` — frozen claims and bars (before measurement).
- `run_lever.py` — lever runner + judge, with the regression gate on the
  exact full-precision frozen value.
- `results_lever.md` — this file.
- `results_lever_data.json` — per-run summaries (210 runs).
- `results_lever_raw.txt` — console output of the run.
- `calibrator.py` (changed) — `lever` parameter: "anchor" (default,
  v0.1.x behaviour), "coupling", "both".
- `tests_calibrator.py` (changed) — 10/10 tests, including two new lever
  tests.
