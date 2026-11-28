"""s09: candidates A and D on the live account (lab.account, lab.compare), on other pools, and what the account took
instead of each refused trade.

A   w["dte"] == 0 and w["opt_iv_chg5"] <= -0.5       expiry day, the option's own IV fell half a point or more in 5 min
D   w["prem_rv5"] <= 1.34                             the premium's own 5-minute volatility is low
"""
import sys
import time
import pandas as pd

t0 = time.time()
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a01_greeks")
import gk
lab = gk.lab

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500); pd.set_option("display.max_columns", 60)
gk.fast_books()
A = "(dte == 0) and (opt_iv_chg5 <= -0.5)"
D = "prem_rv5 <= 1.34"
VARIANTS = {"A  (-0.5)": A, "A  (-0.3)": "(dte == 0) and (opt_iv_chg5 <= -0.3)", "A  (-0.6)": "(dte == 0) and (opt_iv_chg5 <= -0.6)",
            "A  (-0.75)": "(dte == 0) and (opt_iv_chg5 <= -0.75)", "A  (-1.0)": "(dte == 0) and (opt_iv_chg5 <= -1.0)",
            "A, dte <= 1": "(dte <= 1) and (opt_iv_chg5 <= -0.5)",
            "D  (1.34)": D, "D  (1.2)": "prem_rv5 <= 1.2", "D  (1.5)": "prem_rv5 <= 1.5", "D, dte >= 2": "(dte >= 2) and (prem_rv5 <= 1.34)",
            "A or D": f"({A}) or ({D})"}
POOLS = {"live pool (5 books)": lab.LIVE_POOL, "c20_9y alone": ["c20_9y"], "tp_c20_9y alone": ["tp_c20_9y"], "st15_c20_9y alone": ["st15_c20_9y"],
         "c20_9t alone": ["c20_9t"]}
rows = []
keep = {}
for pn, pool in POOLS.items():
    base = lab.account(members=pool)
    sb = lab.summary(base)
    rows.append({"pool": pn, "veto": "none", "sum": sb["sum_pct"], "d_sum": 0.0, "better": 0, "worse": 0, "p_flip": 1.0, "no_best": sb["sum_without_best_day"],
                 "days_up": sb["days_up"], "worst": sb["worst_day"], "trades": sb["trades"], "winners": sb["winners"], "losers": sb["losers"],
                 "expiry": sb["expiry_sum"], "normal": sb["normal_sum"], "last5": round(sum(list(sb["by_day"].values())[-5:]), 1), "by_day_diff": ""})
    for vn, e in VARIANTS.items():
        if pn != "live pool (5 books)" and vn not in ("A  (-0.5)", "D  (1.34)", "A or D"):
            continue
        log = []
        res = lab.account(members=pool, admit=gk.veto_admit(e, log=log))
        s = lab.summary(res)
        c = lab.compare(res, base, show=False)
        rows.append({"pool": pn, "veto": vn, "sum": s["sum_pct"], "d_sum": c["sum_diff"], "better": c["better"], "worse": c["worse"],
                     "p_flip": c["p_signflip"], "no_best": s["sum_without_best_day"], "days_up": s["days_up"], "worst": s["worst_day"],
                     "trades": s["trades"], "winners": s["winners"], "losers": s["losers"], "expiry": s["expiry_sum"], "normal": s["normal_sum"],
                     "last5": round(sum(list(s["by_day"].values())[-5:]), 1), "by_day_diff": " ".join(f"{v:+.0f}" for v in c["by_day"].values())})
        if pn == "live pool (5 books)":
            keep[vn] = (res, log, base)
print(pd.DataFrame(rows).to_string(index=False))

# what the account took instead (live pool)
for vn in ("A  (-0.5)", "D  (1.34)"):
    res, log, base = keep[vn]
    print(f"\n######## {vn}: the account's trades with the veto, against without, on the days that changed")
    for day in sorted(res):
        a = [(t["time_in"], t["src"], t["rr"], round(t["ret_pct"], 1)) for t in base[day]["trades"]]
        b = [(t["time_in"], t["src"], t["rr"], round(t["ret_pct"], 1)) for t in res[day]["trades"]]
        if a == b:
            continue
        gone = [x for x in a if x not in b]
        new = [x for x in b if x not in a]
        print(f"  {day}: day result {base[day]['ret_day_pct']:+.1f} -> {res[day]['ret_day_pct']:+.1f}; trades {len(a)} -> {len(b)}")
        print(f"     no longer taken ({len(gone)}): sum {sum(x[3] for x in gone):+.1f}  winners {sum(x[3] > 0 for x in gone)}  {gone}")
        print(f"     taken instead   ({len(new)}): sum {sum(x[3] for x in new):+.1f}  winners {sum(x[3] > 0 for x in new)}  {new}")
    ref = pd.DataFrame(log, columns=["book", "time_in", "ret"])
    print(f"  refusals (every pool book's trigger counted): {len(ref)}; distinct (time, ret): {ref.drop_duplicates(['time_in', 'ret']).shape[0]}")
print("seconds", round(time.time() - t0, 1))
