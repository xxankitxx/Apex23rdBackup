"""13 Dec, futures desk, step 9: EXPLORATORY, defined AFTER the held-back days had been opened (so not a confirmed
result): what follows once a regime has already lasted 10 minutes? Adds the causal column regime_age to labels.parquet.

regime_age[m] = minutes since the onset of the episode the minute belongs to (0 when the label is "--"); the episode
rule is s7's (same label, gaps of up to 5 minutes bridged), so the age at m uses nothing after m.
Matured event = the first minute of an episode at which regime_age >= 10. Outcome s x move_h. The price-only baseline
is the same thing on the UP / DN labels.
    py -3.13 research/oiregime13dec/futures/s9_matured.py        (run after s7_regimes.py)
"""
import os
import numpy as np
import pandas as pd
import lib

AGE = 10
L = pd.read_parquet(os.path.join(lib.HERE, "labels.parquet"))
m = lib.load()[["day", "minute", "move_15", "move_30", "move_60"]].merge(L, on=["day", "minute"])
DIR = {"FL": 1, "SC": 1, "FS": -1, "LL": -1, "UP": 1, "DN": -1}


def ages(lab, mins):
    out = np.zeros(len(lab), int)
    on, last, cur = None, None, None
    for i, l in enumerate(lab):
        if l == "--":
            continue
        if cur == l and mins[i] - last <= 6:
            pass
        else:
            cur, on = l, mins[i]
        last = mins[i]
        out[i] = mins[i] - on + 1
    return out


m = m.sort_values(["day", "minute"]).reset_index(drop=True)
m["regime_age"] = np.concatenate([ages(q.regime.values, q.minute.values) for _, q in m.groupby("day", sort=True)])
m["px_age"] = np.concatenate([ages(q.px_only.values, q.minute.values) for _, q in m.groupby("day", sort=True)])
L2 = L.merge(m[["day", "minute", "regime_age"]], on=["day", "minute"], how="left") if "regime_age" not in L.columns else L
L2.to_parquet(os.path.join(lib.HERE, "labels.parquet"))


def events(col, age):
    q = m[(m[age] >= AGE) & (m[col] != "--") & (m[col] != "TW") & (m.minute <= 345)].copy()
    prev = q.groupby("day")[age].shift(1)
    q = q[(prev.isna()) | (q[age] < prev) | (q.minute - q.groupby("day").minute.shift(1) > 6) | (q[col] != q.groupby("day")[col].shift(1))]
    q["s"] = q[col].map(DIR)
    for h in (15, 30, 60):
        q[f"c{h}"] = q.s * q[f"move_{h}"]
    return q


R, B = events("regime", "regime_age"), events("px_only", "px_age")
print(f"matured events (age >= {AGE} minutes): futures regimes {len(R)}, price-only {len(B)}")
for lab, sel_r, sel_b in (("discovery", R.disc, B.disc), ("held-back", ~R.disc, ~B.disc)):
    for ed in (False, True):
        r, b = R[sel_r & (R.expiry_day == ed)], B[sel_b & (B.expiry_day == ed)]
        print(f"   -- {lab} {'expiry' if ed else 'normal'} --")
        for nm, x in [(k, r[r.regime == k]) for k in ("FL", "SC", "FS", "LL")] + [("all four", r), ("price only", b)]:
            if len(x) < 3:
                print(f"      {nm:10s}: {len(x)} events")
                continue
            t = f"      {nm:10s}: n {len(x):3d} on {x.day.nunique():2d} days"
            for h in ("c15", "c30", "c60"):
                pdm = x.groupby("day")[h].mean()
                mu, lo, hi, n = lib.boot_days(pdm.values)
                p, k, nn = lib.sign_test(pdm)
                t += f" | {h} {x[h].mean():+6.1f} [{lo:+6.1f},{hi:+6.1f}] d+{k}/{nn}"
            print(t)
