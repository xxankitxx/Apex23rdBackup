"""s11: walk-forward. Would THIS search have found a veto that worked on the next day?
For each test day from the 6th session on: every condition of the aspect (quantile lines re-computed on the EARLIER
days only, the natural-line singles and pairs, the second natural round) is judged on the earlier days alone with the
bar scaled to the history (n >= 6, days >= 3, blocked mean < 0, blocked winners <= 34 %, shuffle p <= 0.05, account sum
up and better on more days than worse). Then the pick is applied to the test day, which it has never seen.
  A = the eligible condition with the lowest shuffle p      B = the one with the largest account gain
  C = every eligible condition together (a trade is refused if any of them refuses it)

    py -3.13 -B s11_walkforward.py 5 9     (test days with index 5..8)      then    ... 9 13     then    ... report
"""
import json
import os
import sys
import time
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a05_breadth")
from common import NUM, CAT, book, shuffle_p, lab
import conds as C
import numpy as np
import pandas as pd

HERE = r"D:\ApexOptions\data\research\16nov\agents\a05_breadth"
pd.set_option("display.width", 250)
DAYS = lab.DISCOVERY

if sys.argv[1] == "report":
    rows = []
    for f in sorted(os.listdir(HERE)):
        if f.startswith("s11_part_") and f.endswith(".json"):
            rows += json.load(open(os.path.join(HERE, f), encoding="utf-8"))
    out = pd.DataFrame(rows).sort_values("test_day").reset_index(drop=True)
    print(out.drop(columns=["A_cond", "B_cond"]).to_string())
    print()
    for _i, r in out.iterrows():
        print(r["test_day"], "| A:", r.get("A_cond"), "| B:", r.get("B_cond"))
    print("\nsum of the account's day difference on the test days (the veto had never seen the day):")
    for tag in ("A", "B", "C"):
        v = out[f"{tag}_diff"].fillna(0.0)
        print(f"  {tag}: {v.sum():+.1f} % over {len(out)} test days; better on {(v > 1e-9).sum()}, worse on {(v < -1e-9).sum()}, "
              f"unchanged on {(v.abs() <= 1e-9).sum()}")
    print("baseline on these test days:", round(out.base_day.sum(), 1))
    out.to_csv(os.path.join(HERE, "s11_walkforward.csv"), index=False)
    sys.exit(0)

k0, k1 = int(sys.argv[1]), int(sys.argv[2])
keep = ["day", "ret_pct", "book", "trigger_t", "t_in"] + ["w_" + x for x in NUM + CAT]
c_all = book("c20_9y")[keep]
pool_all = C.pool_trades()[keep + ["akey"]]
base_all = lab.account()
rows = []
for k in range(k0, min(k1, len(DAYS))):
    t0 = time.time()
    test, past = DAYS[k], DAYS[:k]
    ref = c_all[c_all.day.isin(past)].reset_index(drop=True)
    pool_past = pool_all[pool_all.day.isin(past)].reset_index(drop=True)
    cands = C.quantile_conds(ref) + C.natural_conds(C.NATURAL) + [(a,) for a in C.NATURAL2]
    ret, day = ref.ret_pct.to_numpy(float), ref.day.to_numpy()
    elig, n_shuf = [], 0
    for cond in cands:
        m = C.mask(ref, cond)
        n = int(m.sum())
        if n < 6 or len(set(day[m])) < 3 or ret[m].mean() >= 0 or (ret[m] > 0).mean() > 0.34:
            continue
        n_shuf += 1
        p = shuffle_p(ret, day, m, n_perm=2000)
        if p > 0.05:
            continue
        r = C.account_with(pool_past, C.mask(pool_past, cond), days=past)
        diff = [r[d]["ret_day_pct"] - base_all[d]["ret_day_pct"] for d in past]
        if sum(diff) <= 0 or sum(v > 1e-9 for v in diff) <= sum(v < -1e-9 for v in diff):
            continue
        elig.append({"cond": cond, "p": p, "gain": sum(diff), "n": n})
    pool_test = pool_all[pool_all.day == test].reset_index(drop=True)
    c_test = c_all[c_all.day == test].reset_index(drop=True)
    row = {"test_day": test, "history_days": k, "history_trades": len(ref), "tried": len(cands), "past_size_and_sign": n_shuf,
           "eligible": len(elig), "base_day": round(base_all[test]["ret_day_pct"], 1), "A_cond": None, "B_cond": None}
    for tag in ("A", "B", "C"):
        row[f"{tag}_diff"], row[f"{tag}_blk"] = 0.0, "-"
    if elig:
        picks = {"A": [min(elig, key=lambda e: e["p"])["cond"]], "B": [max(elig, key=lambda e: e["gain"])["cond"]],
                 "C": [e["cond"] for e in elig]}
        for tag, cs in picks.items():
            mp = np.zeros(len(pool_test), bool)
            mc = np.zeros(len(c_test), bool)
            for cond in cs:
                mp |= C.mask(pool_test, cond)
                mc |= C.mask(c_test, cond)
            r = C.account_with(pool_test, mp, days=[test])
            row[f"{tag}_diff"] = round(r[test]["ret_day_pct"] - base_all[test]["ret_day_pct"], 1)
            row[f"{tag}_blk"] = f"{int(mc.sum())} ({int((c_test.ret_pct[mc] <= 0).sum())}L/{int((c_test.ret_pct[mc] > 0).sum())}W)"
        row["A_cond"], row["B_cond"] = C.name(picks["A"][0]), C.name(picks["B"][0])
    rows.append(row)
    print(test, "done in", round(time.time() - t0, 1), "s:", {k_: v for k_, v in row.items() if k_ not in ("A_cond", "B_cond")}, flush=True)
with open(os.path.join(HERE, f"s11_part_{k0:02d}.json"), "w", encoding="utf-8") as fh:
    json.dump(rows, fh, indent=1)
