"""s04: every t28 / lvl / edge book added to the live pool blindly: BEHIND the five c20 books, and AHEAD of them.
Also the book ALONE as the account (whole lots), for reference."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd

pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 400)
bt = lab.books_table()
books = bt[bt.family.isin(["t28", "lvl", "edge"])].book.tolist()
base = lab.account()
sb = lab.summary(base, show=True)
days = sorted(base)
rows = []
for b in books:
    for mode, mem in (("behind", lab.LIVE_POOL + [b]), ("ahead", [b] + lab.LIVE_POOL), ("alone", [b])):
        res = lab.account(members=mem)
        s = lab.summary(res)
        c = lab.compare(res, base, show=False, n_perm=4000)
        own = s["owners"].get(b, 0)
        owndays = len({d for d in res for t in res[d]["trades"] if t["src"] == b})
        ownsum = sum(t["ret_pct"] for d in res for t in res[d]["trades"] if t["src"] == b)
        ownwin = sum(1 for d in res for t in res[d]["trades"] if t["src"] == b and t["pnl_rs"] > 0)
        d_no_best = c["sum_diff"] - max(c["by_day"].values())
        last5 = sum(c["by_day"][d] for d in days[-5:])
        rows.append({"book": b, "mode": mode, "sum": s["sum_pct"], "diff": c["sum_diff"], "diff_xbest": round(d_no_best, 1), "better": c["better"], "worse": c["worse"],
                     "p": c["p_signflip"], "worst": s["worst_day"], "trades": s["trades"], "W": s["winners"], "L": s["losers"],
                     "taken": own, "taken_days": owndays, "taken_win": ownwin, "taken_sum_ret": round(ownsum, 1), "last5_diff": round(last5, 1),
                     "diff_exp": round(sum(v for d, v in c["by_day"].items() if d in lab.EXPIRY), 1),
                     "diff_norm": round(sum(v for d, v in c["by_day"].items() if d not in lab.EXPIRY), 1)})
out = pd.DataFrame(rows)
for mode in ("behind", "ahead", "alone"):
    print(f"\n=== {mode} ===  (baseline sum {sb['sum_pct']:+.1f})")
    print(out[out["mode"] == mode].sort_values("diff", ascending=False).drop(columns="mode").to_string(index=False))
out.to_csv(r"D:\ApexOptions\data\research\16nov\agents\a12_t28\s04_pool_blind.csv", index=False)
