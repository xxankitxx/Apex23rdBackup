"""s09: every condition of this aspect at the ACCOUNT level (the veto on all five pool books, lab.account).
Sets: the 418 quantile-line single conditions of s03, the 136 natural-line conditions of s06, and a second round of
19 natural lines (the last 10-60 seconds, the other books) as singles. For each: own-trade statistics on c20_9y with
the shuffle test, and the account's sum / days better / days worse against the baseline."""
import sys
import time
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a05_breadth")
from common import book, shuffle_p, stats, lab
import conds as C
import numpy as np
import pandas as pd

pd.set_option("display.width", 280)
pd.set_option("display.max_rows", 600)
pd.set_option("display.max_colwidth", 70)

c = book("c20_9y")
pool = C.pool_trades()
base = lab.account()
bsum = lab.summary(base)
# check the key lookup: refusing nothing reproduces the baseline; refusing everything gives no trade
chk = C.account_with(pool, np.zeros(len(pool), bool))
assert all(abs(chk[d]["ret_day_pct"] - base[d]["ret_day_pct"]) < 1e-9 for d in base)
chk = C.account_with(pool, np.ones(len(pool), bool))
assert sum(r["n"] for r in chk.values()) == 0, "key lookup does not match every pool trade"
print("key lookup verified: no veto = baseline, veto all = no trade")

sets = {"quantile": C.quantile_conds(c), "natural": C.natural_conds(C.NATURAL), "natural2": [(a,) for a in C.NATURAL2]}
print({k: len(v) for k, v in sets.items()})
ret, day = c.ret_pct.to_numpy(float), c.day.to_numpy()
t0 = time.time()
rows = []
for sname, cs in sets.items():
    for cond in cs:
        m = C.mask(c, cond)
        s = stats(c, m)
        if s["n"] < 5:
            continue
        r = C.account_with(pool, C.mask(pool, cond))
        diff = [r[d]["ret_day_pct"] - base[d]["ret_day_pct"] for d in sorted(base)]
        s.update(set=sname, cond=C.name(cond), p=shuffle_p(ret, day, m, n_perm=2000),
                 acct_sum=round(sum(r[d]["ret_day_pct"] for d in r), 1), acct_diff=round(sum(diff), 1),
                 better=sum(v > 1e-9 for v in diff), worse=sum(v < -1e-9 for v in diff),
                 acct_trades=sum(r[d]["n"] for d in r), acct_losers=sum(r[d]["losses"] for d in r),
                 diff_wo_best=round(sum(diff) - max(diff), 1), diff_last5=round(sum(diff[-5:]), 1))
        rows.append(s)
res = pd.DataFrame(rows)
print("scan took", round(time.time() - t0, 1), "s;", len(res), "conditions evaluated")
res["bar_own"] = (res.n >= 8) & (res.days >= 4) & (res["mean"] < 0) & (res.win_share <= 0.34) & (res.p <= 0.05)
res["bar_acct"] = (res.acct_diff > 0) & (res.better > res.worse)
res["bar"] = res.bar_own & res.bar_acct
res.to_csv(r"D:\ApexOptions\data\research\16nov\agents\a05_breadth\s09_account_scan.csv", index=False)
cols = ["set", "cond", "n", "days", "los", "win", "sum", "mean", "win_share", "p", "acct_diff", "better", "worse", "diff_wo_best", "diff_last5",
        "acct_trades", "acct_losers", "bar_own", "bar_acct"]
print(f"\nbaseline account: sum {bsum['sum_pct']}, trades {bsum['trades']}, losers {bsum['losers']}")
for sname in sets:
    g = res[res.set == sname]
    print(f"\n[{sname}] {len(g)} conditions: own-trade shuffle p<=0.05: {(g.p <= 0.05).sum()} (chance {0.05 * len(g):.1f}); "
          f"account sum up: {(g.acct_diff > 0).sum()} ({(g.acct_diff > 0).mean():.0%}); account up AND better on more days than worse: "
          f"{g.bar_acct.sum()}; own-trade bar: {g.bar_own.sum()}; BOTH: {g.bar.sum()}")
print("\n== conditions that clear the own-trade bar and the account bar ==")
print(res[res.bar].sort_values("p")[cols].to_string())
print("\n== the 25 conditions with the largest account gain (whatever their own-trade statistics) ==")
print(res.sort_values("acct_diff", ascending=False).head(25)[cols].to_string())
print("\n== distribution of the account effect over all conditions ==")
print(res.groupby("set").acct_diff.describe().round(1))
