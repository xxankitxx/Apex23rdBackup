"""s09: the retest-breakout book in the live account under the quiet-retest condition and a few close variants.
For each: account result, day-by-day difference, leave-one-day-out, and what was added / displaced."""
import sys, json
from harness import *
import pandas as pd

def near(w): return w["dte"] == 0 or bool(w["day_before_expiry"])
V = {
    "t12 | rv<1.0":                    ("spot_dc12_t12", lambda w, trig, taken: w["rv_ratio"] < 1.0),
    "t12 | rv<0.9":                    ("spot_dc12_t12", lambda w, trig, taken: w["rv_ratio"] < 0.9),
    "t12 | rv<1.1":                    ("spot_dc12_t12", lambda w, trig, taken: w["rv_ratio"] < 1.1),
    "t12 | rv<1.0 & near expiry":      ("spot_dc12_t12", lambda w, trig, taken: w["rv_ratio"] < 1.0 and near(w)),
    "t12 | near expiry":               ("spot_dc12_t12", lambda w, trig, taken: near(w)),
    "t12 | rv<1.0 & ordinary day":     ("spot_dc12_t12", lambda w, trig, taken: w["rv_ratio"] < 1.0 and not near(w)),
    "t12 | rv>=1.0 (the opposite)":    ("spot_dc12_t12", lambda w, trig, taken: w["rv_ratio"] >= 1.0),
    "nolock | rv<1.0":                 ("spot_dc12_t12_nolock", lambda w, trig, taken: w["rv_ratio"] < 1.0),
    "1130 | rv<1.0":                   ("spot_dc12_t12_1130", lambda w, trig, taken: w["rv_ratio"] < 1.0),
    "1130 | rv<1.0 & near expiry":     ("spot_dc12_t12_1130", lambda w, trig, taken: w["rv_ratio"] < 1.0 and near(w)),
    "t12 | rv<1.0 & before 13:30":     ("spot_dc12_t12", lambda w, trig, taken: w["rv_ratio"] < 1.0 and sod(trig) < 13.5 * 3600),
}
out = {}
for name, (b, f) in V.items():
    row, r = run([b], {b: f})
    print(fmt(name, row))
    print("     diff by day: " + "  ".join(f"{d[5:]} {v:+.0f}" for d, v in row["by_day_diff"].items()))
    out[name] = {k: v for k, v in row.items()}
json.dump(out, open("s09_retest_account.json", "w"), indent=1)

# leave-one-day-out for the main variant
name = "t12 | rv<1.0"
d = out[name]["by_day_diff"]
tot = sum(d.values())
print(f"\nleave-one-day-out of '{name}': total {tot:+.1f}; min {min(tot - v for v in d.values()):+.1f}; max {max(tot - v for v in d.values()):+.1f}")
print("   days positive diff:", sum(v > 0 for v in d.values()), " negative:", sum(v < 0 for v in d.values()))
