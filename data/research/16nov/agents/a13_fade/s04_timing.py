"""s04: where does the time go (pickle load vs one account run), and the photograph items available for the charter
books (how many trades have each item)."""
import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
t0 = time.time()
import lab
B = lab.books_by_day()
print("pickle load", round(time.time() - t0, 1), "s")
t0 = time.time()
base = lab.account()
print("one account run", round(time.time() - t0, 1), "s")
t0 = time.time()
r = lab.account(members=lab.LIVE_POOL + ["thr_sis"])
print("second account run", round(time.time() - t0, 1), "s")
t0 = time.time()
df = lab.trades()
print("parquet", round(time.time() - t0, 1), "s", df.shape)

import pandas as pd
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 600)
BOOKS = ["fade20", "fade60", "fade60x", "fade3x", "orbfade", "thr_sis", "thr_hw", "fade_switch", "straddle_spike", "premium_momentum"]
wcols = [c for c in df.columns if c.startswith("w_")]
cov = pd.DataFrame({b: df[df.book == b][wcols].notna().sum() for b in BOOKS})
cov["dtype"] = [str(df[c].dtype) for c in wcols]
print(cov.to_string())
# the log of the base account on 16 Nov, to see the idle stretch
r16 = base["2026-11-16"]
print({k: v for k, v in r16.items() if k not in ("trades", "log")})
for t in r16["trades"]:
    print(t["src"], t["time_in"], t["time_out"], t["rr"], t["strike"], t["ret_pct"], t["reason"])
print("occupied minutes by day:", {d[5:]: base[d]["occupied_min"] for d in sorted(base)})
