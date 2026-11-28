"""s05: when is the live account busy / idle? and the by-day effect of the blind additions."""
import sys; sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); import lab
import pandas as pd, numpy as np
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500)
base = lab.account()
def sod(t): return (t + 19800) % 86400
def hm(s): return f"{int(s//3600):02d}:{int(s%3600//60):02d}"
tot_occ = 0
for d in lab.DISCOVERY:
    r = base[d]
    tr = r["trades"]
    seq = " ".join(f"{hm(sod(t['trigger_t']))}-{hm(sod(t['t_out']))}({t['pnl_rs']/1000:+.0f})" for t in tr)
    print(f"{d[5:]} n={r['n']:2d} day {r['ret_day_pct']:+6.1f} occ {r['occupied_min']:5.0f} min | {seq}")
    tot_occ += r["occupied_min"]
print("total occupied min", tot_occ, "of", 13 * 375, "=", round(tot_occ / (13 * 375), 3))
# hour histogram of account trades and their results
rows = [{"day": d, "h": int(sod(t["trigger_t"]) // 3600), "ret": t["ret_pct"], "pnl": t["pnl_rs"]} for d in base for t in base[d]["trades"]]
a = pd.DataFrame(rows)
print(a.groupby("h").agg(n=("ret", "size"), days=("day", "nunique"), win=("ret", lambda x: (x > 0).mean()), mean=("ret", "mean"), sum=("ret", "sum")).round(2))
for b in ["spot_dc12_t12", "spot_dc12_t12_1130", "spot_orb45", "spot_ft_prem10", "spot_dual"]:
    r = lab.account(members=lab.LIVE_POOL + [b])
    print("\n", b, "behind:")
    lab.summary(r, show=True)
    lab.compare(r, base)
