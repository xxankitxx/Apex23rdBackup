"""s18a: the midday window (trigger 11:00 <= t < 13:30) for lvl_trail_re as a HOLDING guest: the account, the trades
it takes, the c20 trades it loses. (Kept short: the machine is busy.)"""
import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a12_t28")
from common import lab, gate_for, sod, decomp
import pandas as pd

pd.set_option("display.width", 320); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 500)
t0 = time.time()
base = lab.account()
print(f"[one account run: {time.time() - t0:.1f} s incl. loading]")
A, Bn = 11 * 3600, 13.5 * 3600
MID_H = lambda trig, t, w, taken: A <= sod(trig) < Bn            # noqa: E731
t1 = time.time()
resh = lab.account(members=lab.LIVE_POOL + ["lvl_trail_re"], admit=gate_for(["lvl_trail_re"], MID_H))
print(f"[second account run: {time.time() - t1:.1f} s]")
print("live account:"); lab.summary(base, show=True)
print("with lvl_trail_re admitted for triggers 11:00-13:30:"); lab.summary(resh, show=True)
c = lab.compare(resh, base)
tr = []
for d in sorted(resh):
    for t in resh[d]["trades"]:
        if t["src"] == "lvl_trail_re":
            tr.append({"day": d[5:], "in": t["time_in"], "out": t["time_out"], "rr": t["rr"], "strike": int(t["strike"]), "entry": t["entry"], "exit": t["exit"],
                       "ret": round(t["ret_pct"], 1), "why": str(t["why"])[:34], "reason": str(t["reason"])[:44]})
tr = pd.DataFrame(tr)
print(tr.to_string(index=False))
print("guest trades", len(tr), "on", tr.day.nunique(), "days; winners", int((tr.ret > 0).sum()), "sum", round(tr.ret.sum(), 1), "mean", round(tr.ret.mean(), 2), "by day:",
      {d: round(v, 1) for d, v in tr.groupby("day").ret.sum().items()})
print("c20 trades lost / gained:", decomp(resh, base, ["lvl_trail_re"]))
lost = []
for d in sorted(resh):
    nk = {(t["src"], round(t["t_in"])) for t in resh[d]["trades"]}
    for t in base[d]["trades"]:
        if (t["src"], round(t["t_in"])) not in nk:
            lost.append((d[5:], t["src"], t["time_in"], t["rr"], round(t["ret_pct"], 1)))
print("lost c20 trades:", lost)
