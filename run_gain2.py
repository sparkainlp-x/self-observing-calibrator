# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Run the extended gain sweep v0.1.2 (see PREREG_GAIN2.md).

SELF-fine at gains {2.0 (control), 4.0, 8.0}, same seeds/sigmas as v0.1.0/1.1,
targets D* loaded from the frozen v0.1.0 reference on disk (never re-measured).
Regression gate: the gain-2.0 mean var ratio must reproduce the frozen v0.1.1
value 0.9590731201295668 within 1e-9 (exact full-precision constant, not a
rounded printout), or the run aborts. Judges H1-H5. Stdlib only.

Usage: python3 run_gain2.py (writes results_gain2_data.json; redirect stdout
to results_gain2_raw.txt)
"""
import json
import math
import sys

from calibrator import DELTA_MAX, run

SEEDS = (7, 21, 42, 3, 11, 13, 17, 23, 29, 31)
SIGMAS = (0.00, 0.05, 0.10, 0.15, 0.20, 0.30, 0.40)
SIGMAS_POS = tuple(s for s in SIGMAS if s > 0.0)
GAINS = (2.0, 4.0, 8.0)
FROZEN_RATIO_20 = 0.9590731201295668
FROZEN_SAT_20 = 0.4093666666666667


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
    with open("results_gain2_data.json", "w") as f:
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
    print("sigma | g=2.0 | g=4.0 | g=8.0")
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

    # Regression gate: gain 2.0 must reproduce v0.1.1 exactly.
    if abs(mean_ratio[2.0] - FROZEN_RATIO_20) > 1e-9:
        print(f"REGRESSION GATE FAILED: gain-2.0 ratio {mean_ratio[2.0]:.6f}"
              f" != frozen v0.1.1 {FROZEN_RATIO_20}. Aborting before judging.",
              file=sys.stderr)
        sys.exit(1)
    print(f"\nRegression gate OK: gain-2.0 ratio {mean_ratio[2.0]:.4f} == "
          f"frozen v0.1.1 {FROZEN_RATIO_20}.")

    h1_pass = mean_ratio[8.0] >= mean_ratio[4.0] - 0.002
    h2_pass = mean_ratio[4.0] <= FROZEN_RATIO_20
    h3_pass = all(max_ratio[g] <= 1.00 for g in (4.0, 8.0))
    h4_pass = all(mean_off[g] <= 0.001 for g in (4.0, 8.0))
    h5_pass = sats[8.0] > sats[4.0] > FROZEN_SAT_20
    print("\nScoreboard (bars frozen in PREREG_GAIN2.md):")
    print(f"H1 curve stops improving by 8.0: ratio 8.0 {mean_ratio[8.0]:.3f}"
          f" vs 4.0 {mean_ratio[4.0]:.3f}, diff"
          f" {mean_ratio[8.0] - mean_ratio[4.0]:+.4f}"
          f" (bar >= -0.002) -> {'PASS' if h1_pass else 'FAIL'}")
    print(f"H2 gain 4.0 still helps: ratio 4.0 {mean_ratio[4.0]:.3f} vs"
          f" frozen 2.0 {FROZEN_RATIO_20:.3f}"
          f" -> {'PASS' if h2_pass else 'FAIL'}")
    for g in (4.0, 8.0):
        print(f"H3 never destabilizes, g={g}: max ratio {max_ratio[g]:.3f}"
              f" (bar <= 1.00) -> {'PASS' if max_ratio[g] <= 1.00 else 'FAIL'}")
    for g in (4.0, 8.0):
        print(f"H4 holds target, g={g}: mean |off| {mean_off[g]:.4f}"
              f" (bar <= 0.001) -> {'PASS' if mean_off[g] <= 0.001 else 'FAIL'}")
    print(f"H5 saturation grows: sat 2.0={FROZEN_SAT_20:.3f},"
          f" 4.0={sats[4.0]:.3f}, 8.0={sats[8.0]:.3f}"
          f" -> {'PASS' if h5_pass else 'FAIL'}")
    n_pass = sum([h1_pass, h2_pass, h3_pass, h4_pass, h5_pass])
    print(f"\nScore: {n_pass}/5 claims PASS "
          f"(H3/H4 counted once across gains).")
    print("Mean ratios: " + ", ".join(f"g={g}: {mean_ratio[g]:.3f}"
                                       for g in GAINS))
    print("Mean |offset|: " + ", ".join(f"g={g}: {mean_off[g]:.4f}"
                                         for g in GAINS))


if __name__ == "__main__":
    main()
