"""13 Dec, futures desk, step 8: small tables for findings.md. Reads labels.parquet and episodes.csv. Prints only.

(a) sizes of the futures book against the option walls; (b) the futures book's standing lean in the first half hour
against the rest of the day (one definition, no variants: mean lean over 09:20-09:45 against F[15:15] - F[09:45]);
(c) spread of the fast readings; (d) every episode of 20 minutes or more, all days.
    py -3.13 research/oiregime13dec/futures/s8_extra.py
"""
import os
import numpy as np
import pandas as pd
import lib

m = lib.load()
L = pd.read_parquet(os.path.join(lib.HERE, "labels.parquet"))
m = m.merge(L[["day", "minute", "lean", "net_rest", "bdev", "cdev", "mis", "regime"]], on=["day", "minute"])
core = m[(m.minute >= 5) & (m.minute <= 360)]
print("== (a) sizes ==")
print(f"   resting futures orders, median: buy {core.fut_tbq.median() / 1e3:,.0f} k units, sell {core.fut_tsq.median() / 1e3:,.0f} k units "
      f"(together {(core.fut_tbq + core.fut_tsq).median() / 65:,.0f} lots, {((core.fut_tbq + core.fut_tsq) * core.fut).median() / 1e7:,.0f} crore notional)")
print(f"   call wall OI median {core.cwall_oi.median() / 1e6:.1f} M units, put wall {core.pwall_oi.median() / 1e6:.1f} M; futures OI {core.fut_oi.median() / 1e6:.1f} M; "
      f"futures volume a minute {core.fut_vol.median():,.0f} units")
print(f"   |net resting| (tbq - tsq) median {core.net_rest.abs().median() / 1e3:,.0f} k units; between-day sd of the day's mean lean {core.groupby('day').lean.mean().std():.2f}, within-day sd median {core.groupby('day').lean.std().median():.2f}")

print("\n== (b) the book's standing lean at 09:20-09:45 and the rest of the day ==")
a = m[(m.minute >= 5) & (m.minute <= 30)].groupby("day").lean.mean()
f30 = m[m.minute == 30].set_index("day").F
f360 = m[m.minute == 360].set_index("day").F
d = pd.DataFrame(dict(lean=a, rest=f360 - f30, disc=m.groupby("day").disc.first(), ed=m.groupby("day").expiry_day.first()))
for lab, q in (("discovery", d[d.disc]), ("held-back", d[~d.disc])):
    s = np.sign(q.lean) * q.rest
    p, k, n = lib.sign_test(s)
    print(f"   {lab}: days {len(q)}, more resting buys on {(q.lean > 0).sum()}; sign(lean) x rest-of-day move mean {s.mean():+.1f} points, right {k}/{n} p={p:.2f}; corr {np.corrcoef(q.lean, q.rest)[0, 1]:+.2f}")
# the lean of the day before against today (carried book)
dl = m[(m.minute >= 5) & (m.minute <= 360)].groupby("day").lean.mean()
dmv = (f360 - m[m.minute == 5].set_index("day").F)
x = pd.DataFrame(dict(prev=dl.shift(1), mv=dmv, disc=d.disc)).dropna()
for lab, q in (("discovery", x[x.disc]), ("held-back", x[~x.disc])):
    s = np.sign(q.prev) * q.mv
    p, k, n = lib.sign_test(s)
    print(f"   {lab}: yesterday's mean lean against today's move: mean {s.mean():+.1f}, right {k}/{n} p={p:.2f}")
print(f"   day-to-day correlation of the mean lean: {np.corrcoef(dl[1:], dl[:-1])[0, 1]:+.2f}")

print("\n== (c) spread of the fast readings (points), normal days ==")
q = core[~core.expiry_day]
for c in ("bdev", "cdev", "mis"):
    print(f"   {c}: sd {q[c].std():.1f}, 5-95 % {q[c].quantile(.05):+.1f} .. {q[c].quantile(.95):+.1f}; discovery sd {q[q.disc][c].std():.1f}, held-back sd {q[~q.disc][c].std():.1f}")

print("\n== (d) every episode of 20 minutes or more ==")
E = pd.read_csv(os.path.join(lib.HERE, "episodes.csv"))
big = E[(E.dur >= 20) & (E.regime != "TW")].sort_values(["day", "onset"])
name = dict(FL="fresh longs driving", SC="short-covering rally", FS="fresh shorts pressing", LL="long liquidation")
print(f"   {len(big)} episodes on {big.day.nunique()} days (discovery {int(big.disc.sum())}, held-back {int((~big.disc).sum())})")
for r in big.itertuples():
    tag = ("held-back" if not r.disc else "discovery") + (", expiry day" if r.expiry_day else "") + (", roll week" if r.roll_week else "")
    print(f"   | {r.day} | {r.time} | {name[r.regime]} | {r.dur} | {r.dOI_30 / 1e3:+,.0f} k ({r.notional_cr:+,.0f} cr) | {r.nf_30 / 1e3:+,.0f} k | {r.in_move:+.0f} | "
          f"{'' if pd.isna(r.c30) else format(r.c30, '+.0f')} | {'' if pd.isna(r.c60) else format(r.c60, '+.0f')} | {tag} |")
for lab, q in (("discovery", big[big.disc]), ("held-back", big[~big.disc])):
    print(f"   {lab}: {len(q)} long episodes; move with the regime inside the episode {q.in_move.mean():+.1f} (positive in {int((q.in_move > 0).sum())}); "
          f"30 minutes after the onset {q.c30.mean():+.1f} (positive in {int((q.c30 > 0).sum())}/{int(q.c30.notna().sum())})")
print("   note: an episode is called long only after the fact. At the onset nobody knows it will last.")
tw = E[(E.regime == "TW") & (E.dur >= 20)]
print(f"   two-way episodes of 20 minutes or more: {len(tw)} on {tw.day.nunique()} days; forward's net move inside them: mean |move| {tw.in_move.abs().mean():.1f} points over a median {tw.dur.median():.0f} minutes")
