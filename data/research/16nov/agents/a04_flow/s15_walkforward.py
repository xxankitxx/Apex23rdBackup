"""s15: the chase check with its cut-off LEARNED FROM EARLIER DAYS ONLY, and the bench's own numbers for the live pool.

Rule R2 (written before the run): on day d the cut-off is the lowest of 0.60, 0.63, 0.66, 0.69, 0.72, 0.75, 0.78 for
which the non-c20 trades of the days BEFORE d with with_vol_share300 above it number at least 100 and have a negative
mean return; no such cut-off, or fewer than 3 earlier days: no veto that day.
Applied to (a) the live pool, (b) LIVE + t28_gap and (c) LIVE + lvl_trail_re with the check on the added book only and
on every pool book.
"""
import os

import numpy as np
import pandas as pd

import flowlib as F
from flowlib import lab
import fsim

CUTS = (0.60, 0.63, 0.66, 0.69, 0.72, 0.75, 0.78)
df = pd.read_parquet(os.path.join(lab.HERE, "disc", "trades.parquet"), columns=["day", "book", "family", "ret_pct", "w_with_vol_share300"])
assert set(df.day.unique()) <= set(lab.DISCOVERY)
non = df[~df.family.isin(["c20", "c20_twin", "account", "raw", "control", "straddle", "apex"])]
chosen = {}
for day in lab.DISCOVERY:
    prev = non[non.day < day]
    c = None
    if prev.day.nunique() >= 3:
        for cut in CUTS:
            fl = prev[prev.w_with_vol_share300 > cut]
            if len(fl) >= 100 and fl.ret_pct.mean() < 0:
                c = cut
                break
    chosen[day] = c
print("cut-off learned from earlier days (R2): " + "  ".join(f"{d[5:]} {c}" for d, c in chosen.items()))
print("   for reference, the flagged non-c20 mean return on ALL earlier days at each cut-off, by day:")
for day in lab.DISCOVERY[3:]:
    prev = non[non.day < day]
    print(f"   before {day[5:]}: " + "  ".join(f">{cut:.2f}: {prev[prev.w_with_vol_share300 > cut].ret_pct.mean():+.2f} ({int((prev.w_with_vol_share300 > cut).sum())})" for cut in CUTS))


def wv(PL):
    return np.array([np.nan if (p["t"].get("weather_trig") or {}).get("with_vol_share300") is None else float(p["t"]["weather_trig"]["with_vol_share300"]) for p in PL.P])


def wf_mask(PL, only=None):
    x = wv(PL)
    m = np.zeros(PL.n, bool)
    for di, day in enumerate(lab.DISCOVERY):
        if chosen[day] is not None:
            m |= (PL.day_of == di) & (x > chosen[day])
    if only:
        m &= np.array([p["book"] == only for p in PL.P])
    return m


live = fsim.Pool()
print(f"\n(a) live pool; simulator check {live.check():.4f}")
ln, res, diff = live.line(wf_mask(live), "   walk-forward chase check on the five live books")
print(ln)
print("   diff by day: " + "  ".join(f"{d[5:]} {v:+.0f}" for d, v in zip(lab.DISCOVERY, diff)))
isy = np.array([p["book"] == "c20_9y" for p in live.P])
r = np.array([p["ret"] for p in live.P])
m = wf_mask(live)
print(f"   c20_9y trades blocked {int((m & isy).sum())} ({int((r[m & isy] > 0).sum())} W, sum {r[m & isy].sum():+.1f}) on {len(set(live.day_of[m & isy]))} days")
for X in ("t28_gap", "lvl_trail_re"):
    PL = fsim.Pool(F.LIVE + [X])
    print(f"\n({X}) LIVE + {X}; simulator check {PL.check():.4f}")
    blind = PL.base
    print(f"   blind: {blind.sum():+.1f} ({(blind - live.base).sum():+.1f} vs live)")
    for tag, mk in (("check on the book only, fixed 0.69", (wv(PL) > 0.69) & np.array([p["book"] == X for p in PL.P])),
                    ("check on the book only, walk-forward", wf_mask(PL, only=X)),
                    ("check on every pool book, walk-forward", wf_mask(PL))):
        res = PL.sim(mk)
        d_live, d_blind = res - live.base, res - blind
        isx = np.array([p["book"] == X for p in PL.P])
        rr = np.array([p["ret"] for p in PL.P])
        print(f"   {tag}: {res.sum():+.1f} ({d_live.sum():+.1f} vs live: better {int((d_live > 1e-9).sum())} worse {int((d_live < -1e-9).sum())}; "
              f"{d_blind.sum():+.1f} vs blind: better {int((d_blind > 1e-9).sum())} worse {int((d_blind < -1e-9).sum())}); "
              f"{X} trades flagged {int((mk & isx).sum())} ({int((rr[mk & isx] > 0).sum())} W, sum {rr[mk & isx].sum():+.1f}); last 6 sessions vs live {d_live[7:].sum():+.1f}")

print("\nthe bench's own numbers for the live pool, fixed cut-offs:")
base = lab.account()
for cut in (0.69, 0.72):
    print(f"--- block when w['with_vol_share300'] > {cut}")
    lab.veto_test(lambda row, c=cut: row["w_with_vol_share300"] > c, books=["c20_9y"])
    res = lab.account(admit=F.admit_veto(lambda w, t, c=cut: w["with_vol_share300"] > c))
    lab.summary(res, show=True)
    lab.compare(res, base)
