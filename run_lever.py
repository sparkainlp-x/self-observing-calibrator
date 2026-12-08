# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Run the coupling-lever experiment v0.2.0 (see PREREG_LEVER.md).

SELF-fine at gain 4.0, levers {anchor (control), coupling, both}, same
seeds/sigmas as v0.1.0/v0.1.1/v0.1.2, targets D* loaded from the frozen
v0.1.0 reference on disk (never re-measured). Regression gate: the
anchor-control mean var ratio must reproduce the frozen v0.1.2 gain-4.0
value 0.9558675706021177 within 1e-9 (exact full-precision constant), or
the run aborts. Judges L1-L6. Stdlib only.

Usage: python3 run_lever.py (writes results_lever_data.json; redirect stdout
to results_lever_raw.txt)
"""
import json
import math
import sys

from calibrator import DELTA_MAX, run

SEEDS = (7, 21, 42, 3, 11, 13, 17, 23, 29, 31)
SIGMAS = (0.00, 0.05, 0.10, 0.15, 0.20, 0.30, 0.40)
SIGMAS_POS = tuple(s for s in SIGMAS if s > 0.0)
LEVERS = ("anchor", "coupling", "both")
GAIN = 4.0
FROZEN_RATIO_ANCHOR = 0.9558675706021177


def mean(xs):
    return sum(xs) / len(xs)


def main():
    with open("results_reference.json") as f:
        ref = json.load(f)
    print(f"Reference loaded: {len(ref)} frozen D* values (v0.1.0 Phase 1).")
    data = {}
    for lever in LEVERS:
        for seed in SEEDS:
            for sigma in SIGMAS:
                d_star = ref[f"{seed}|{sigma}"]["d_star"]
                r = run(seed, sigma, "SELF", d_star=d_star,
                        observer="fine", gain=GAIN, lever=lever)
                sat = mean([1.0 if abs(x) >= DELTA_MAX - 1e-9 else 0.0
                            for x in r["deltas"]])
                data[f"{lever}|{seed}|{sigma}"] = {
                    "mean": r["mean"], "var": r["var"], "mad": r["mad"],
                    "corr": r["corr"], "offset": r["mean"] - d_star,
                    "sat": sat}
    with open("results_lever_data.json", "w") as f:
        json.dump(data, f, indent=1, sort_keys=True)
    print(f"Lever run done: {len(data)} runs.")

    def var_of(lever, sigma):
        return mean([data[f"{lever}|{s}|{sigma}"]["var"] for s in SEEDS])

    def obs_var(sigma):
        return mean([ref[f"{s}|{sigma}"]["var"] for s in SEEDS])

    def off_of(lever, sigma):
        return mean([data[f"{lever}|{s}|{sigma}"]["offset"] for s in SEEDS])

    def sat_of(lever):
        return mean([data[f"{lever}|{s}|{sg}"]["sat"]
                     for s in SEEDS for sg in SIGMAS_POS])

    ratios = {}
    print("\nPer-sigma var ratios SELF-fine/OBS (10-seed means):")
    print("sigma | anchor | coupling | both")
    for sigma in SIGMAS_POS:
        row = [var_of(l, sigma) / obs_var(sigma) for l in LEVERS]
        for l, v in zip(LEVERS, row):
            ratios.setdefault(l, []).append(v)
        print(f"{sigma:.2f} | " + " | ".join(f"{v:.3f}" for v in row))
    mean_ratio = {l: mean(v) for l, v in ratios.items()}
    max_ratio = {l: max(v) for l, v in ratios.items()}
    mean_off = {l: mean([abs(off_of(l, s)) for s in SIGMAS_POS])
                for l in LEVERS}
    sats = {l: sat_of(l) for l in LEVERS}

    # Regression gate: anchor control must reproduce v0.1.2 exactly.
    if abs(mean_ratio["anchor"] - FROZEN_RATIO_ANCHOR) > 1e-9:
        print(f"REGRESSION GATE FAILED: anchor ratio {mean_ratio['anchor']:.6f}"
              f" != frozen v0.1.2 {FROZEN_RATIO_ANCHOR}. Aborting before"
              " judging.", file=sys.stderr)
        sys.exit(1)
    print(f"\nRegression gate OK: anchor ratio {mean_ratio['anchor']:.4f} =="
          f" frozen v0.1.2 {FROZEN_RATIO_ANCHOR}.")

    l1_pass = mean_ratio["both"] <= mean_ratio["anchor"] - 0.002
    l2_pass = mean_ratio["both"] <= 0.950
    l3_pass = mean_ratio["coupling"] >= mean_ratio["anchor"] - 0.002
    l4_pass = max_ratio["both"] <= 1.00
    l5_pass = mean_off["both"] <= 0.001
    gap_low = ratios["both"][0] - ratios["anchor"][0]
    gap_high = ratios["both"][-1] - ratios["anchor"][-1]
    l6_pass = gap_low < gap_high
    print("\nScoreboard (bars frozen in PREREG_LEVER.md):")
    print(f"L1 BOTH beats ANCHOR: {mean_ratio['both']:.3f} vs"
          f" {mean_ratio['anchor']:.3f}, diff"
          f" {mean_ratio['both'] - mean_ratio['anchor']:+.4f}"
          f" (bar <= -0.002) -> {'PASS' if l1_pass else 'FAIL'}")
    print(f"L2 BOTH clears 0.950: {mean_ratio['both']:.3f}"
          f" -> {'PASS' if l2_pass else 'FAIL'}")
    print(f"L3 anchor is essential: coupling {mean_ratio['coupling']:.3f} vs"
          f" anchor {mean_ratio['anchor']:.3f}, diff"
          f" {mean_ratio['coupling'] - mean_ratio['anchor']:+.4f}"
          f" (bar >= -0.002) -> {'PASS' if l3_pass else 'FAIL'}")
    print(f"L4 BOTH never destabilizes: max ratio {max_ratio['both']:.3f}"
          f" (bar <= 1.00) -> {'PASS' if l4_pass else 'FAIL'}")
    print(f"L5 BOTH holds target: mean |off| {mean_off['both']:.4f}"
          f" (bar <= 0.001) -> {'PASS' if l5_pass else 'FAIL'}")
    print(f"L6 helps most at low sigma: gap 0.05 {gap_low:+.4f} vs gap 0.40"
          f" {gap_high:+.4f} -> {'PASS' if l6_pass else 'FAIL'}")
    n_pass = sum([l1_pass, l2_pass, l3_pass, l4_pass, l5_pass, l6_pass])
    print(f"\nScore: {n_pass}/6 claims PASS.")
    print("Mean ratios: " + ", ".join(f"{l}: {mean_ratio[l]:.3f}"
                                       for l in LEVERS))
    print("Mean |offset|: " + ", ".join(f"{l}: {mean_off[l]:.4f}"
                                         for l in LEVERS))
    print("Saturation: " + ", ".join(f"{l}: {sats[l]:.3f}" for l in LEVERS))


if __name__ == "__main__":
    main()
