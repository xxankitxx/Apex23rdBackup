"""s02: anatomy of the live pool against its leader alone. Which trades do the siblings add, which leader trades are
lost because the account is occupied, and what was the leader doing when a sibling took the account?"""
import bisect
from common import *

B = books_with_ts()
base = acct(LIVE)
lead = acct(["c20_9y"])
print("live pool :", short(base))
print("c20_9y    :", short(lead))
lab.compare(base, lead)
print()

tot_add = tot_lost = 0.0
rows = []
for d in DAYS:
    P = {tkey(t): t for t in base[d]["trades"]}
    L = {tkey(t): t for t in lead[d]["trades"]}
    ly = B[d]["c20_9y"]["trades"]                       # the leader's own book
    added = [t for k, t in P.items() if t["src"] != "c20_9y"]
    lost = [t for k, t in L.items() if k not in P]
    print(f"== {d} {'EXPIRY' if d in EXP else 'normal'}: pool {base[d]['ret_day_pct']:+.1f}  leader alone {lead[d]['ret_day_pct']:+.1f}  "
          f"diff {base[d]['ret_day_pct'] - lead[d]['ret_day_pct']:+.1f}   counts {base[d]['counts']}")
    for t in sorted(added, key=lambda x: x["trigger_t"]):
        trig = t["trigger_t"]
        # leader's own state at this trigger
        holding = [x for x in ly if (x.get("trigger_t") or x["t_in"]) < trig < x["t_out"]]
        same = [x for x in ly if abs((x.get("trigger_t") or x["t_in"]) - trig) < 1.5 and x["key"] == t["key"]]
        state = "leader fired same second (??)" if same else ("leader HOLDING its own trade" if holding else "leader flat and silent (its veto or its state)")
        # the leader's next trigger after this one, and whether the account was occupied then
        nxt = [x for x in ly if (x.get("trigger_t") or x["t_in"]) > trig]
        clash = [x for x in nxt if (x.get("trigger_t") or x["t_in"]) < t["t_out"]]
        print(f"   ADD  {t['time_in']} -> {t['time_out']} {t['src']:8s} {t['strike']:.0f}{t['rr']} {t['ret_pct']:+7.2f} %  [{t['why']}] exit [{t['reason']}]  | {state}"
              + (f" | leader triggers during it: " + ", ".join(f"{x['time_in']} {x['ret_pct']:+.1f}" for x in clash) if clash else ""))
        tot_add += t["ret_pct"]
        rows.append(dict(day=d, kind="add", src=t["src"], time=t["time_in"], ret=t["ret_pct"], state=state, exp=d in EXP, why=t["why"], hold_clash=len(clash)))
    for t in sorted(lost, key=lambda x: x["trigger_t"]):
        print(f"   LOST {t['time_in']} -> {t['time_out']} c20_9y   {t['strike']:.0f}{t['rr']} {t['ret_pct']:+7.2f} %  [{t['why']}] exit [{t['reason']}]")
        tot_lost += t["ret_pct"]
        rows.append(dict(day=d, kind="lost", src="c20_9y", time=t["time_in"], ret=t["ret_pct"], state="", exp=d in EXP, why=t["why"], hold_clash=0))
print()
import pandas as pd
r = pd.DataFrame(rows)
print("ADDED by siblings (trade %, simple sums):")
a = r[r.kind == "add"]
print(a.groupby(["exp", "src"]).agg(n=("ret", "size"), wins=("ret", lambda x: (x > 0).sum()), sum=("ret", "sum"), mean=("ret", "mean")).round(1).to_string())
print(a.groupby(["exp", "state"]).agg(n=("ret", "size"), wins=("ret", lambda x: (x > 0).sum()), sum=("ret", "sum"), mean=("ret", "mean")).round(1).to_string())
print("LOST leader trades (account occupied by a sibling's trade):")
l = r[r.kind == "lost"]
print(l.groupby(["exp"]).agg(n=("ret", "size"), wins=("ret", lambda x: (x > 0).sum()), sum=("ret", "sum"), mean=("ret", "mean")).round(1).to_string())
print(f"total added {tot_add:+.1f} % of trade returns in {len(a)} trades; lost {tot_lost:+.1f} % in {len(l)} trades")
r.to_csv(os.path.join(HERE, "s02_anatomy.csv"), index=False)
