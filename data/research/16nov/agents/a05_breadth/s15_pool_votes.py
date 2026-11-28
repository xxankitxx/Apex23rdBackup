"""s15: what the sibling "votes" mean inside the account.
(1) the baseline account's trades by owner: the trades it took from a sibling because c20_9y was silent;
(2) c20_9y alone against the pool; (3) R-019 as registered changes nothing because a sibling takes the same entry;
(4) the last five sessions under each of the aspect's leading conditions (what would have happened this week)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a05_breadth")
from common import lab
import conds as C
import pandas as pd

pd.set_option("display.width", 250)
base = lab.account()
days = sorted(base)
rows = []
for d in days:
    for x in base[d]["trades"]:
        rows.append({"day": d, "src": x["src"], "ret": x["ret_pct"], "pnl": x["pnl_rs"], "time_in": x["time_in"], "reason": x["reason"]})
a = pd.DataFrame(rows)
print("== the baseline account's 103 trades by owner ==")
print(a.groupby("src").agg(n=("ret", "size"), winners=("ret", lambda x: int((x > 0).sum())), sum_ret=("ret", "sum"), mean_ret=("ret", "mean"),
                           pnl_rs=("pnl", "sum"), days=("day", "nunique")).round(1))
o = a[a.src != "c20_9y"]
print(f"\ntaken from a sibling (c20_9y silent or busy): {len(o)} trades on {o.day.nunique()} days, {int((o.ret > 0).sum())} winners, "
      f"{int((o.ret <= 0).sum())} losers, sum of returns {o.ret.sum():+.1f} %, mean {o.ret.mean():+.2f} %, rupees {o.pnl.sum():+,.0f}")
print(o.to_string())

print("\n== c20_9y alone against the five-book pool ==")
y = lab.account(members=["c20_9y"])
lab.summary(y, show=True)
lab.compare(y, base)

print("\n== R-019 as registered: on the triggers it refuses c20_9y, who takes the account? ==")
r = lab.account(members=[{"book": "c20_9y", "rule": "R-019"}, "c20_9s", "c20_9v", "c20_9x", "c20_9t"])
n_block = sum(r[d]["counts"]["rule_block"] for d in days)
same = 0
for d in days:
    b_tr = {round(x["trigger_t"], 2): x for x in base[d]["trades"]}
    for x in r[d]["trades"]:
        k = round(x["trigger_t"], 2)
        if k in b_tr and b_tr[k]["src"] == "c20_9y" and x["src"] != "c20_9y":
            same += 1
print(f"R-019 refused c20_9y {n_block} times; on {same} of them a sibling took the account in the same second; "
      f"account trades {sum(r[d]['n'] for d in days)} (baseline {sum(base[d]['n'] for d in days)})")

print("\n== the last five sessions (9, 11, 12, 13, 16 Nov) under the aspect's leading conditions ==")
pool = C.pool_trades()
last5 = days[-5:]
rows = []
for cond in ((("ep_n_cross", "<", 8),), (("breadth900_dir", "<", 0.5), ("hw_at_ext30", "<", 0.05)), (("fn300", "<", 0.0),),
             (("agree_same", "<", 7),), (("breadth_dir", "<", 0.25),), (("hw_n_with", "<=", 3),), (("hw_at_ext30", "<", 0.05),)):
    rr = C.account_with(pool, C.mask(pool, cond))
    rows.append({"veto": C.name(cond), **{d[5:]: round(rr[d]["ret_day_pct"] - base[d]["ret_day_pct"], 1) for d in last5},
                 "last5": round(sum(rr[d]["ret_day_pct"] - base[d]["ret_day_pct"] for d in last5), 1),
                 "first8": round(sum(rr[d]["ret_day_pct"] - base[d]["ret_day_pct"] for d in days[:-5]), 1),
                 "blocks_16Nov_loser": rr["2026-11-16"]["n"] == 0})
print(pd.DataFrame(rows).to_string())
print("(agree_same < 7 here is applied with the line 7 to every pool book, which refuses nearly every sibling trade; the book-specific vote is in s08)")
