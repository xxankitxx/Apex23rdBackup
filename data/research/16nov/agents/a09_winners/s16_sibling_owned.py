"""s16: the account trades NOT owned by c20_9y in the live pool (triggers c20_9y did not have: its two entry vetoes or
its own position kept it out), and what the proposal does to winners / losers of the account."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd

pd.set_option("display.width", 250)
base = lab.account()
rows = []
for day in lab.DISCOVERY:
    for x in base[day]["trades"]:
        rows.append(dict(day=day, src=x["src"], time_in=x["time_in"], rr=x["rr"], ret_pct=x["ret_pct"], pnl_rs=x["pnl_rs"], reason=x["reason"]))
t = pd.DataFrame(rows)
print("live account trades by owner:")
print(t.groupby("src").agg(n=("ret_pct", "size"), days=("day", "nunique"), winners=("ret_pct", lambda s: int((s > 0).sum())),
                           sum_ret=("ret_pct", "sum"), mean_ret=("ret_pct", "mean"), pnl_rs=("pnl_rs", "sum")).round(1).to_string())
o = t[t.src != "c20_9y"]
print()
print("not owned by c20_9y: %d trades on %d days, %d winners, sum of trade results %+.1f %%, rupees %+.0f" % (
    len(o), o.day.nunique(), (o.ret_pct > 0).sum(), o.ret_pct.sum(), o.pnl_rs.sum()))
print(o.groupby("day").agg(n=("ret_pct", "size"), sum_ret=("ret_pct", "sum"), pnl_rs=("pnl_rs", "sum")).round(1).to_string())
a = lab.account(members=["c20_9y"])
print()
print("c20_9y alone against the live pool:")
lab.summary(a, show=True)
lab.compare(a, base)
