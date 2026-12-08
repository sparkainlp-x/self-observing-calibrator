# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
"""Run the self-observing calibrator experiment v0.1.0 (see PREREG.md).

Phase 1 (reference): OBS-ONLY for every (seed, sigma) -> D*(seed, sigma),
saved to results_reference.json and reloaded from disk for Phase 2.
Phase 2 (test): SELF-fine, SELF-coarse, CAL-ONLY against the frozen D*.
Judges C1-C6 and prints the scoreboard. Stdlib only.

Usage: python3 run_calibrator.py  (writes results_reference.json,
results_calibrator_data.json; redirect stdout to results_calibrator_raw.txt)
"""
import json
import math

from calibrator import run

SEEDS = (7, 21, 42, 3, 11, 13, 17, 23, 29, 31)
SIGMAS = (0.00, 0.05, 0.10, 0.15, 0.20, 0.30, 0.40)
SIGMAS_POS = tuple(s for s in SIGMAS if s > 0.0)


def mean(xs):
    return sum(xs) / len(xs)


def main():
    # ---- Phase 1: reference ----
    ref = {}
    for seed in SEEDS:
        for sigma in SIGMAS:
            r = run(seed, sigma, "OBS")
            ref[f"{seed}|{sigma}"] = {"d_star": r["mean"], "var": r["var"]}
    with open("results_reference.json", "w") as f:
        json.dump(ref, f, indent=1, sort_keys=True)
    print(f"Phase 1 done: {len(ref)} OBS reference runs; D* frozen to disk.")

    # ---- Phase 2: test against the frozen reference on disk ----
    with open("results_reference.json") as f:
        ref = json.load(f)
    data = {}
    for seed in SEEDS:
        for sigma in SIGMAS:
            d_star = ref[f"{seed}|{sigma}"]["d_star"]
            for mode, observer in (("SELF", "fine"), ("SELF", "coarse"),
                                   ("CAL", "fine")):
                key = f"{seed}|{sigma}|{mode}-{observer}"
                r = run(seed, sigma, mode, d_star=d_star, observer=observer)
                data[key] = {"mean": r["mean"], "var": r["var"],
                             "mad": r["mad"], "corr": r["corr"],
                             "offset": r["mean"] - d_star}
    with open("results_calibrator_data.json", "w") as f:
        json.dump(data, f, indent=1, sort_keys=True)
    print(f"Phase 2 done: {len(data)} test runs.")

    # ---- Judge ----
    def var_of(mode_obs, sigma):
        return mean([ref[f"{s}|{sigma}"]["var"] if mode_obs == "OBS" else
                     data[f"{s}|{sigma}|{mode_obs}"]["var"] for s in SEEDS])

    def off_of(mode_obs, sigma):
        return mean([data[f"{s}|{sigma}|{mode_obs}"]["offset"] for s in SEEDS])

    print("\nPer-sigma table (10-seed means):")
    print("sigma | OBS var | SELF-f var | SELF-c var | CAL var |"
          " SELF-f off | CAL off | ratio f | ratio c")
    ratios_f, ratios_c = [], []
    for sigma in SIGMAS_POS:
        vo = var_of("OBS", sigma)
        vf = var_of("SELF-fine", sigma)
        vc = var_of("SELF-coarse", sigma)
        va = var_of("CAL-fine", sigma)
        of = off_of("SELF-fine", sigma)
        oa = off_of("CAL-fine", sigma)
        rf, rc = vf / vo, vc / vo
        ratios_f.append(rf)
        ratios_c.append(rc)
        print(f"{sigma:.2f} | {vo:.5f} | {vf:.5f} | {vc:.5f} | {va:.5f} |"
              f" {of:+.4f} | {oa:+.4f} | {rf:.3f} | {rc:.3f}")
    c1 = mean(ratios_f)
    c6 = mean(ratios_c)
    c5 = max(ratios_f)
    c2_self = mean([abs(off_of("SELF-fine", s)) for s in SIGMAS_POS])
    c2_cal = mean([abs(off_of("CAL-fine", s)) for s in SIGMAS_POS])
    c4 = mean([off_of("CAL-fine", s) for s in SIGMAS_POS])
    c3 = mean([data[f"{s}|{sg}|SELF-fine"]["corr"]
               for s in SEEDS for sg in SIGMAS_POS])
    print("\nScoreboard (bars frozen in PREREG.md):")
    print(f"C1 primary, loop stabilizes: mean var ratio SELF-f/OBS = {c1:.3f}"
          f" (bar <= 0.975) -> {'PASS' if c1 <= 0.975 else 'FAIL'}")
    print(f"C2 loop holds target vs blind: |off| SELF-f = {c2_self:.4f},"
          f" CAL = {c2_cal:.4f}, gap = {c2_cal - c2_self:.4f}"
          f" (bar >= 0.002) -> {'PASS' if c2_cal - c2_self >= 0.002 else 'FAIL'}")
    print(f"C3 delta observation-driven: corr = {c3:.3f}"
          f" (bar >= 0.50) -> {'PASS' if c3 >= 0.50 else 'FAIL'}")
    print(f"C4 blind correction overshoots: CAL offset = {c4:+.4f}"
          f" (bar >= +0.002) -> {'PASS' if c4 >= 0.002 else 'FAIL'}")
    print(f"C5 loop never destabilizes: max var ratio = {c5:.3f}"
          f" (bar <= 1.00) -> {'PASS' if c5 <= 1.00 else 'FAIL'}")
    print(f"C6 coarse observer: mean var ratio SELF-c/OBS = {c6:.3f}"
          f" (bar <= 0.975) -> {'PASS' if c6 <= 0.975 else 'FAIL'}")
    n_pass = sum([c1 <= 0.975, c2_cal - c2_self >= 0.002, c3 >= 0.50,
                  c4 >= 0.002, c5 <= 1.00, c6 <= 0.975])
    print(f"\nScore: {n_pass}/6 claims PASS.")
    d0 = mean([ref[f"{s}|0.0"]["d_star"] for s in SEEDS])
    print(f"D0 (noiseless, detuned, 10-seed mean) = {d0:.4f}.")


if __name__ == "__main__":
    main()
