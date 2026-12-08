# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Run the gain sweep v0.1.1 (see PREREG_GAIN.md).

SELF-fine at gains {0.25, 0.5, 1.0, 2.0}, same seeds/sigmas as v0.1.0,
targets D* loaded from the frozen v0.1.0 reference on disk (never re-measured).
Regression gate: the gain-0.5 mean var ratio must reproduce the frozen v0.1.0
value 0.9789 within 1e-9, or the run aborts. Judges G1-G5. Stdlib only.

Usage: python3 run_gain.py (writes results_gain_data.json; redirect stdout
to results_gain_raw.txt)
"""
import json
import math
import sys

from calibrator import DELTA_MAX, run

SEEDS = (7, 21, 42, 3, 11, 13, 17, 23, 29, 31)
SIGMAS = (0.00, 0.05, 0.10, 0.15, 0.20, 0.30, 0.40)
SIGMAS_POS = tuple(s for s in SIGMAS if s > 0.0)
GAINS = (0.25, 0.5, 1.0, 2.0)
FROZEN_RATIO_05 = 0.978867043421522  # exact v0.1.0 value (see PREREG_GAIN.md)


def mean(xs):
    return sum(xs) / len(xs)


def main():
    with open("results_reference.json") as f:
        ref = json.load(f)
    print(f"Reference loaded: {len(ref)} frozen D* values (v0.1.0 Phase 1).")
    data = {}
    for gain in GAINS:
        for seed in SEEDS:
            for sigma in SIGMAS:
                d_star = ref[f"{seed}|{sigma}"]["d_star"]
                r = run(seed, sigma, "SELF", d_star=d_star,
                        observer="fine", gain=gain)
                sat = mean([1.0 if abs(x) >= DELTA_MAX - 1e-9 else 0.0
                            for x in r["deltas"]])
                data[f"{gain}|{seed}|{sigma}"] = {
                    "mean": r["mean"], "var": r["var"], "mad": r["mad"],
                    "corr": r["corr"], "offset": r["mean"] - d_star,
                    "sat": sat}
    with open("results_gain_data.json", "w") as f:
        json.dump(data, f, indent=1, sort_keys=True)
    print(f"Sweep done: {len(data)} runs.")

    def var_of(gain, sigma):
        return mean([data[f"{gain}|{s}|{sigma}"]["var"] for s in SEEDS])

    def obs_var(sigma):
        return mean([ref[f"{s}|{sigma}"]["var"] for s in SEEDS])

    def off_of(gain, sigma):
        return mean([data[f"{gain}|{s}|{sigma}"]["offset"] for s in SEEDS])

    def sat_of(gain):
        return mean([data[f"{gain}|{s}|{sg}"]["sat"]
                     for s in SEEDS for sg in SIGMAS_POS])

    ratios = {}
    print("\nPer-sigma var ratios SELF-fine/OBS (10-seed means):")
    print("sigma | g=0.25 | g=0.5 | g=1.0 | g=2.0")
    for sigma in SIGMAS_POS:
        row = [var_of(g, sigma) / obs_var(sigma) for g in GAINS]
        for g, v in zip(GAINS, row):
            ratios.setdefault(g, []).append(v)
        print(f"{sigma:.2f} | " + " | ".join(f"{v:.3f}" for v in row))
    mean_ratio = {g: mean(v) for g, v in ratios.items()}
    max_ratio = {g: max(v) for g, v in ratios.items()}
    mean_off = {g: mean([abs(off_of(g, s)) for s in SIGMAS_POS])
                for g in GAINS}
    sats = {g: sat_of(g) for g in GAINS}

    # Regression gate: gain 0.5 must reproduce v0.1.0 exactly.
    if abs(mean_ratio[0.5] - FROZEN_RATIO_05) > 1e-9:
        print(f"REGRESSION GATE FAILED: gain-0.5 ratio {mean_ratio[0.5]:.6f}"
              f" != frozen v0.1.0 {FROZEN_RATIO_05}. Aborting before judging.",
              file=sys.stderr)
        sys.exit(1)
    print(f"\nRegression gate OK: gain-0.5 ratio {mean_ratio[0.5]:.4f} == "
          f"frozen v0.1.0 {FROZEN_RATIO_05}.")

    g1 = min(mean_ratio.values())
    g1_pass = g1 <= 0.975
    g2_pass = mean_ratio[1.0] <= mean_ratio[0.5]
    g3_pass = all(max_ratio[g] <= 1.00 for g in (0.25, 1.0, 2.0))
    g4_pass = all(mean_off[g] <= 0.001 for g in (0.25, 1.0, 2.0))
    g5_pass = sats[2.0] > sats[1.0] > sats[0.25]
    print("\nScoreboard (bars frozen in PREREG_GAIN.md):")
    print(f"G1 some gain clears the bar: best mean ratio = {g1:.3f}"
          f" (gain {[g for g in GAINS if mean_ratio[g] == g1][0]})"
          f" (bar <= 0.975) -> {'PASS' if g1_pass else 'FAIL'}")
    print(f"G2 doubling helps: ratio g=1.0 {mean_ratio[1.0]:.3f} vs"
          f" g=0.5 {mean_ratio[0.5]:.3f} -> {'PASS' if g2_pass else 'FAIL'}")
    for g in (0.25, 1.0, 2.0):
        print(f"G3 never destabilizes, g={g}: max ratio {max_ratio[g]:.3f}"
              f" (bar <= 1.00) -> {'PASS' if max_ratio[g] <= 1.00 else 'FAIL'}")
    for g in (0.25, 1.0, 2.0):
        print(f"G4 holds target, g={g}: mean |off| {mean_off[g]:.4f}"
              f" (bar <= 0.001) -> {'PASS' if mean_off[g] <= 0.001 else 'FAIL'}")
    print(f"G5 saturation grows with gain: sat 0.25={sats[0.25]:.3f},"
          f" 1.0={sats[1.0]:.3f}, 2.0={sats[2.0]:.3f}"
          f" -> {'PASS' if g5_pass else 'FAIL'}")
    n_pass = sum([g1_pass, g2_pass, g3_pass, g4_pass, g5_pass])
    print(f"\nScore: {n_pass}/5 claims PASS "
          f"(G3/G4 counted once across gains).")
    print("Mean ratios: " + ", ".join(f"g={g}: {mean_ratio[g]:.3f}"
                                       for g in GAINS))
    print("Mean |offset|: " + ", ".join(f"g={g}: {mean_off[g]:.4f}"
                                         for g in GAINS))


if __name__ == "__main__":
    main()
