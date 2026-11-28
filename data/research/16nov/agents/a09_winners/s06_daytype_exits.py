"""s06: which exit twin suits which DAY TYPE. tp_c20_9y differs from c20_9y only on expiry days (take profit at +60 %),
st15_c20_9y only on normal days (sell a trade that has gone nowhere after 15 minutes). Arbitration on w["expiry_day"]:
the first book of the pool is st15_c20_9y on a normal day and tp_c20_9y on an expiry day."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import numpy as np
import pandas as pd

pd.set_option("display.width", 280)
pd.set_option("display.max_columns", 60)
pd.set_option("display.max_rows", 400)

base = lab.account()
REST = ["c20_9s", "c20_9v", "c20_9x", "c20_9t"]


def daytype_admit(trig, m, t, taken, books):
    w = t.get("weather_trig") or {}
    exp = w.get("expiry_day")
    if exp is None:
        return "photograph item missing" if m["book"] in ("st15_c20_9y", "tp_c20_9y") else None
    if m["book"] == "st15_c20_9y" and exp:
        return "expiry day: tp_c20_9y owns"
    if m["book"] == "tp_c20_9y" and not exp:
        return "normal day: st15_c20_9y owns"
    return None


print("== A. pool [st15_c20_9y, tp_c20_9y, c20_9y, c20_9s, c20_9v, c20_9x, c20_9t], st15 only on normal days, tp only on expiry days")
A = lab.account(members=["st15_c20_9y", "tp_c20_9y", "c20_9y"] + REST, admit=daytype_admit)
sA = lab.summary(A, show=True)
cA = lab.compare(A, base)
print("   last five sessions: %.1f (baseline %.1f)" % (sum(sA["by_day"][d] for d in lab.DISCOVERY[-5:]), sum(lab.summary(base)["by_day"][d] for d in lab.DISCOVERY[-5:])))

print()
print("== B. each half alone")
T = lab.account(members=["tp_c20_9y", "c20_9y"] + REST)
print("tp first:"); lab.summary(T, show=True); lab.compare(T, base)
S = lab.account(members=["st15_c20_9y", "c20_9y"] + REST)
print("st15 first:"); lab.summary(S, show=True); lab.compare(S, base)

print()
print("== C. the account trades that differ, A against the baseline")
for day in lab.DISCOVERY:
    a = {(round(x["trigger_t"]), x["key"]): x for x in A[day]["trades"]}
    b = {(round(x["trigger_t"]), x["key"]): x for x in base[day]["trades"]}
    for k in sorted(set(a) | set(b)):
        xa, xb = a.get(k), b.get(k)
        if xa and xb and abs(xa["exit"] - xb["exit"]) < 1e-9 and xa["t_out"] == xb["t_out"]:
            continue
        fa = f"{xa['src']:12s} {xa['time_in']}-{xa['time_out']} {xa['ret_pct']:+6.1f} % {xa['reason']}" if xa else "-- not taken --"
        fb = f"{xb['src']:8s} {xb['time_in']}-{xb['time_out']} {xb['ret_pct']:+6.1f} % {xb['reason']}" if xb else "-- not taken --"
        print(f"  {day}  NEW {fa:75s} | OLD {fb}")

print()
print("== D. the take-profit level on expiry days, from each c20_9y expiry trade's own peak (book level, no knock-on):")
print("      a trade whose peak reached +X % is booked at +X %, every other trade keeps its c20_9y result")
df = lab.trades()
y = df[(df.book == "c20_9y") & (df.expiry_day)].copy()
y["peak_pct"] = 100 * y.peak_pts / y.entry
tp = df[(df.book == "tp_c20_9y") & (df.expiry_day)]
print("   c20_9y expiry trades: %d on %d days, sum of trade results %+.1f %%; real tp_c20_9y twin: %d trades, sum %+.1f %%"
      % (len(y), y.day.nunique(), y.ret_pct.sum(), len(tp), tp.ret_pct.sum()))
rows = []
for X in (30, 40, 50, 55, 60, 65, 70, 80, 90, 100, 120):
    hit = y.peak_pct >= X
    new = np.where(hit, X, y.ret_pct)
    d = new - y.ret_pct
    byday = pd.Series(d, index=y.index).groupby(y.day).sum()
    rows.append(dict(X=X, trades_hit=int(hit.sum()), days_hit=int(y.day[hit].nunique()), hit_better=int((d[hit] > 0).sum()), hit_worse=int((d[hit] < 0).sum()),
                     sum_change=round(float(d.sum()), 1), **{k[5:]: round(float(v), 1) for k, v in byday.items()}))
print(pd.DataFrame(rows).to_string(index=False))
print("   the c20_9y expiry trades that peaked at +50 % or more:")
print(y[y.peak_pct >= 50][["day", "time_in", "time_out", "rr", "entry", "ret_pct", "peak_pct", "reason", "hold_s"]].round(1).to_string(index=False))
print("   the real twin on the same triggers:")
yy = y.assign(trig_s=y.trigger_t.round(0))
tt = tp.assign(trig_s=tp.trigger_t.round(0))
mm = yy.merge(tt, on=["day", "trig_s", "key"], suffixes=("_y", "_tp"))
ch = mm[(mm.t_out_y - mm.t_out_tp).abs() > 1]
print(ch[["day", "time_in_y", "ret_pct_y", "ret_pct_tp", "peak_pct", "reason_y", "reason_tp", "time_out_y", "time_out_tp"]].round(1).to_string(index=False))

print()
print("== E. the stall exit on normal days: st15_c20_9y against c20_9y on the same trigger")
yn = df[(df.book == "c20_9y") & (~df.expiry_day)].assign(trig_s=lambda x: x.trigger_t.round(0))
sn = df[(df.book == "st15_c20_9y") & (~df.expiry_day)].assign(trig_s=lambda x: x.trigger_t.round(0))
mm = yn.merge(sn, on=["day", "trig_s", "key"], suffixes=("_y", "_st"), how="outer", indicator=True)
print("   c20_9y normal trades %d, st15 %d, matched %d, only st15 %d, only 9y %d" % (len(yn), len(sn), (mm._merge == "both").sum(), (mm._merge == "right_only").sum(), (mm._merge == "left_only").sum()))
ch = mm[(mm._merge == "both") & ((mm.t_out_y - mm.t_out_st).abs() > 1)]
print(ch[["day", "time_in_y", "ret_pct_y", "ret_pct_st", "reason_y", "reason_st", "time_out_y", "time_out_st"]].round(1).to_string(index=False))
print("   stall exits: %d on %d days; on those trades c20_9y made %+.1f %%, the stall exit %+.1f %%" % (len(ch), ch.day.nunique(), ch.ret_pct_y.sum(), ch.ret_pct_st.sum()))
print("   trades only st15 has (time freed by a stall exit):")
print(mm[mm._merge == "right_only"][["day", "time_in_st", "time_out_st", "ret_pct_st", "reason_st"]].round(1).to_string(index=False))
print("   trades only c20_9y has:")
print(mm[mm._merge == "left_only"][["day", "time_in_y", "time_out_y", "ret_pct_y", "reason_y"]].round(1).to_string(index=False))
