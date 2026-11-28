"""s18: the near-misses confirmed with the engine's own simulator (lab.account / lab.compare)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import arb

base = lab.account()
print("N1: c20_9e owns the trade when w['er_day'] >= 0.08 (it differs from c20_9y's exits on expiry days only)")
r = lab.account(members=lab.LIVE_POOL + ["c20_9e"], admit=arb.make_admit(lambda w, t, k: w["er_day"] >= 0.08, quick="c20_9e", strict=True))
lab.summary(r, show=True)
lab.compare(r, base)
print()
print("N2: c20_9t owns the trade when the account's last trade today lost AND w['er_day'] >= 0.08")
r = lab.account(admit=arb.make_admit(lambda w, t, k: bool(k) and k[-1]["pnl_rs"] < 0 and w["er_day"] >= 0.08, quick="c20_9t"))
lab.summary(r, show=True)
lab.compare(r, base)
