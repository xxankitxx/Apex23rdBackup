"""s06: the entries a sibling makes that the leader does not ('solo' entries), in each book's OWN record, whether or not
the account could take them. Shared = same trigger second (+-1 s) and same contract as a c20_9y trade.
For a solo entry: was the leader holding its own trade at that second, or flat?  How long since the leader's last exit?"""
import pandas as pd
from common import *
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 300)

B = lab.books_by_day()
LEAD = "c20_9y"
rows = []
for d in DAYS:
    ly = B[d][LEAD]["trades"]
    lk = {}
    for x in ly:
        tt = round(x.get("trigger_t") or x["t_in"])
        for dt in (-1, 0, 1):
            lk[(tt + dt, x["key"])] = x
    for b in ["c20_9s", "c20_9v", "c20_9x", "c20_9t", "c20_9e", "c20_9h", "c20_8x", "fx_c20_9y", "st15_c20_9y", "tp_c20_9y"]:
        for t in B[d][b]["trades"]:
            trig = t.get("trigger_t") or t["t_in"]
            sh = lk.get((round(trig), t["key"]))
            hold = [x for x in ly if (x.get("trigger_t") or x["t_in"]) < trig - 1 and trig < x["t_out"]]
            prev = [x for x in ly if x["t_out"] <= trig]
            since = (trig - max(x["t_out"] for x in prev)) / 60.0 if prev else None
            lastret = max(prev, key=lambda x: x["t_out"])["ret_pct"] if prev else None
            rows.append(dict(day=d, exp=d in EXP, book=b, time=t["time_in"], key=t["key"].split("|", 3)[3], ret=t["ret_pct"], why=t["why"], reason=t["reason"],
                             cls="shared" if sh else ("solo, leader holding" if hold else "solo, leader flat"),
                             lead_ret=sh["ret_pct"] if sh else None, since_lead_exit_min=since, lead_last_ret=lastret,
                             hold_min=(t["t_out"] - t["t_in"]) / 60.0))
r = pd.DataFrame(rows)
r.to_csv(os.path.join(HERE, "s06_solo.csv"), index=False)
g = r.groupby(["book", "exp", "cls"]).agg(n=("ret", "size"), days=("day", "nunique"), W=("ret", lambda x: (x > 0).sum()), mean=("ret", "mean"), sum=("ret", "sum"),
                                         lead_sum=("lead_ret", "sum")).round(1)
print(g.to_string())

print("\nc20_9x entries that c20_9y did not take (the leader's own IV-rich / OI-wall vetoes, R-018, frozen 4 Nov), leader flat:")
x = r[(r.book == "c20_9x") & (r.cls == "solo, leader flat")]
print(x[["day", "exp", "time", "key", "ret", "why", "reason", "since_lead_exit_min"]].round(1).to_string())
for nm, sel in (("all", x), ("expiry", x[x.exp]), ("normal", x[~x.exp]), ("from 5 Nov (after the freeze)", x[x.day >= "2026-11-05"]),
                ("from 5 Nov, expiry", x[(x.day >= "2026-11-05") & x.exp]), ("from 5 Nov, normal", x[(x.day >= "2026-11-05") & ~x.exp])):
    print(f"  {nm:32s} n {len(sel):2d}  W {(sel.ret > 0).sum():2d}  sum {sel.ret.sum():+7.1f}  mean {sel.ret.mean() if len(sel) else 0:+6.1f}  days {sel.day.nunique()}")

print("\nc20_9t solo entries (leader flat), normal days:")
x = r[(r.book == "c20_9t") & (r.cls != "shared") & (~r.exp)]
print(x[["day", "time", "key", "ret", "cls", "why", "reason", "since_lead_exit_min", "lead_last_ret", "hold_min"]].round(1).to_string())
print("c20_9t solo entries, expiry days:")
x = r[(r.book == "c20_9t") & (r.cls != "shared") & (r.exp)]
print(x[["day", "time", "key", "ret", "cls", "why", "reason", "since_lead_exit_min", "lead_last_ret", "hold_min"]].round(1).to_string())
