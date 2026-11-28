"""s02: the baseline account, timing of lab.account, the structure of one trade, and how the pool books overlap."""
import sys
import time
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd

pd.set_option("display.width", 250)
pd.set_option("display.max_rows", 500)

t0 = time.time()
base = lab.account()
print("account() took", round(time.time() - t0, 2), "s")
s = lab.summary(base, show=True)

B = lab.books_by_day()
t = B["2026-11-16"]["c20_9y"]["trades"][0]
print("\ntrade keys:", sorted(k for k in t if k != "weather_trig"))
w = t["weather_trig"]
print("photo items:", len(w))
for k in ("breadth_dir", "agree_same", "ep_with", "ep_type", "hw_n_with", "bn60", "held_same", "fires5_same"):
    print("  ", k, w.get(k))

# one account day record
r = base["2026-11-16"]
print("\naccount record keys:", list(r.keys()))
print("counts:", r["counts"])
print("account trade keys:", sorted(r["trades"][0].keys()))

# c20_9y alone, and each pool book alone
for b in lab.LIVE_POOL:
    print("\n", b, "alone:")
    lab.summary(lab.account(members=[b]), show=True)

# overlap: how many c20_9y triggers are shared with each sibling (same trigger second)
df = lab.trades()
c = df[df.book == "c20_9y"][["day", "trigger_t", "ret_pct"]]
for b in lab.LIVE_POOL[1:]:
    o = df[df.book == b][["day", "trigger_t", "ret_pct"]]
    mm = c.merge(o, on=["day", "trigger_t"], suffixes=("_y", "_o"))
    print(f"{b}: {len(o)} trades, {len(mm)} share c20_9y's trigger second; corr of returns on shared {mm.ret_pct_y.corr(mm.ret_pct_o):.2f}")
