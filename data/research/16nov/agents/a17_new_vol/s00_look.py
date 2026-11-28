"""s00: what the 12 fastlab discovery sessions look like for a volatility idea. Prints one line a day."""
import time

import numpy as np

import common as C
from common import FL, lab

t0 = time.time()
print("days:", C.DAYS)
for day in C.DAYS:
    t1 = time.time()
    D = C.load(day)
    X = FL.features(D)
    fs = D["fs"]
    ok = np.isfinite(fs)
    st = X["straddle"]
    iv = X["iv"]
    def at(a, hhmm):
        i = FL.row_of(hhmm)
        seg = a[max(0, i - 30):i + 1]
        seg = seg[np.isfinite(seg)]
        return float(seg[-1]) if len(seg) else float("nan")
    print(f"{day} exp {D['expiry']} dte {C.dte(D)} K {len(D['K'])} fwd {fs[ok][0]:.0f}->{fs[ok][-1]:.0f} rng {np.nanmax(fs) - np.nanmin(fs):.0f} "
          f"strad 09:20 {at(st, '09:20'):.0f} 11:00 {at(st, '11:00'):.0f} 13:00 {at(st, '13:00'):.0f} 15:00 {at(st, '15:00'):.0f} "
          f"iv 09:20 {at(iv, '09:20'):.1f} 13:00 {at(iv, '13:00'):.1f} 15:00 {at(iv, '15:00'):.1f} "
          f"rent med {np.nanmedian(X['rent']):.2f} black {int(D['black'].sum())} s  [{time.time() - t1:.1f} s]", flush=True)
print(f"total {time.time() - t0:.0f} s")

print("\nthe live account's trades by day (lab.account):")
res = lab.account()
for day in sorted(res):
    tr = res[day]["trades"]
    print(day, f"{res[day]['ret_day_pct']:+.1f} %", " ".join(
        f"{time.strftime('%H:%M', time.gmtime(t['t_in'] + 19800))}-{time.strftime('%H:%M', time.gmtime(t['t_out'] + 19800))}{t.get('rr', '?')[0]}{t['ret_pct']:+.0f}"
        for t in tr))
