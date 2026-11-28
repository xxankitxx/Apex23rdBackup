"""s04: day-by-day account results for the unconditional exit owners, and the day-level oracle (the best that any
selector between 'c20_9y first' and 'c20_9t first' could do if it knew the day in advance)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd

pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 60)

REST = ["c20_9s", "c20_9v", "c20_9x"]
V = {
    "live": lab.LIVE_POOL,
    "9y_alone": ["c20_9y"],
    "9t_first": ["c20_9t", "c20_9y"] + REST,
    "9t_alone": ["c20_9t"],
    "tp_first": ["tp_c20_9y", "c20_9y"] + REST + ["c20_9t"],
    "st15_first": ["st15_c20_9y", "c20_9y"] + REST + ["c20_9t"],
    "tp_st15": ["tp_c20_9y", "st15_c20_9y", "c20_9y"] + REST + ["c20_9t"],
    "9v_first": ["c20_9v", "c20_9y", "c20_9s", "c20_9x", "c20_9t"],
}
R = {k: lab.account(members=m) for k, m in V.items()}
tab = pd.DataFrame({k: {d: r[d]["ret_day_pct"] for d in r} for k, r in R.items()})
tab["expiry"] = [d in lab.EXPIRY for d in tab.index]
tab["n_live"] = [R["live"][d]["n"] for d in tab.index]
tab["n_9t_first"] = [R["9t_first"][d]["n"] for d in tab.index]
print(tab.round(1).to_string())
print(tab.drop(columns=["expiry"]).sum().round(1).to_string())
orc = tab[["live", "9t_first"]].max(axis=1)
print()
print("day-level oracle between live and 9t_first: sum %.1f (live %.1f): gain %.1f, from days:" % (orc.sum(), tab.live.sum(), orc.sum() - tab.live.sum()))
print((tab["9t_first"] - tab["live"]).round(1).to_string())
print()
print("tp_st15 against live:")
lab.compare(R["tp_st15"], R["live"])
lab.summary(R["tp_st15"], show=True)
print("st15_first against live:")
lab.compare(R["st15_first"], R["live"])
print("tp_first against live:")
lab.compare(R["tp_first"], R["live"])
