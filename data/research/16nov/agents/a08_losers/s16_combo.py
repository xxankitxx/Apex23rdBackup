"""s16: the final table. Each proposal alone and together, against the live account, day by day, with the sum without
the best day, without 27 Oct, the worst leave-one-day-out difference and the last five sessions."""
import os
import sys

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import props

pd.set_option("display.width", 280)
base = lab.account()
bs = lab.summary(base)
rows = [{"account": "live (baseline)", "sum": bs["sum_pct"], "wo_best_day": bs["sum_without_best_day"], "expiry": bs["expiry_sum"], "normal": bs["normal_sum"],
         "last5": round(sum(base[x]["ret_day_pct"] for x in lab.DISCOVERY[-5:]), 1), "days_up": bs["days_up"], "worst": bs["worst_day"],
         "trades": bs["trades"], "win": bs["winners"], "lose": bs["losers"], "diff": 0.0, "better": 0, "worse": 0, "p": 1.0, "diff_wo_best_diff": 0.0}]
keep = {}
for name, kw in (("P1", dict(p1=True, p2=False)), ("P2", dict(p1=False, p2=True)), ("SL (normal-day side lock)", dict(p1=False, p2=False, sl=True)),
                 ("P1+P2", dict(p1=True, p2=True)), ("P1+P2+SL", dict(p1=True, p2=True, sl=True)),
                 ("P1+P2+P3", dict(p1=True, p2=True, p3=True)), ("P1+P2+P3+SL", dict(p1=True, p2=True, p3=True, sl=True))):
    r = lab.account(members=props.MEMBERS, admit=props.admit(**kw))
    keep[name] = r
    s = lab.summary(r)
    c = lab.compare(r, base, show=False)
    d = list(c["by_day"].values())
    rows.append({"account": name, "sum": s["sum_pct"], "wo_best_day": s["sum_without_best_day"], "expiry": s["expiry_sum"], "normal": s["normal_sum"],
                 "last5": round(sum(r[x]["ret_day_pct"] for x in lab.DISCOVERY[-5:]), 1), "days_up": s["days_up"], "worst": s["worst_day"],
                 "trades": s["trades"], "win": s["winners"], "lose": s["losers"], "diff": c["sum_diff"], "better": c["better"], "worse": c["worse"],
                 "p": c["p_signflip"], "diff_wo_best_diff": round(sum(d) - max(d), 1)})
print(pd.DataFrame(rows).to_string(index=False))
print("\nday by day (% of the day's Rs 1,00,000):")
T = pd.DataFrame({"live": {d: base[d]["ret_day_pct"] for d in lab.DISCOVERY}})
for name, r in keep.items():
    T[name] = pd.Series({d: r[d]["ret_day_pct"] for d in lab.DISCOVERY})
T["expiry"] = [d in lab.EXPIRY for d in T.index]
print(T.round(1).to_string())
for name in ("P1+P2", "P1+P2+SL", "P1+P2+P3+SL"):
    print(f"\n## {name} against the live account")
    lab.summary(keep[name], show=True)
    lab.compare(keep[name], base)
