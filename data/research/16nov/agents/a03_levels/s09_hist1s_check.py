"""s09: INDEPENDENT per-second check of the leads on the broker-seconds year of 14 Nov (data/research/hist1s):
  classes_run.parquet   the real c20_9x class, normal days, per-second futures + a model option chain (393 trades)
  expiry_class.parquet  the real class on expiry days, real option seconds (639 trades on 48 sessions)
Only sessions BEFORE 19 Oct 2026 are read (row filter; the per-day futures files are opened only for those days).
Caveat: both files were written on 14 Nov, before the 15 Nov fastlab fixes (theta unit, gap bridging); use them for
the RELATIVE comparison blocked-vs-kept, not for the level of the returns.

For each trade: the day's high / low of the future up to the second before the entry, the room to the extreme ahead,
in points and in units of the +10 % move (0.10 x premium / |delta|, delta taken as 0.55 normal / 0.65 expiry), the
opening gap of the spot (1-minute history) in the trade's direction, and yesterday's floor pivots ahead."""
import glob
import os
import numpy as np
import pandas as pd

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 300)
H = r"D:\ApexOptions\data\research\hist1s"
W = r"D:\ApexOptions\data\research\14nov\work\h1"
CUT = "2026-10-19"
flt = [("day", "<", CUT)]
N = pd.read_parquet(os.path.join(H, "classes_run.parquet"), filters=flt)
N = N[N.book == "c20_9x"].reset_index(drop=True)
E = pd.read_parquet(os.path.join(H, "expiry_class.parquet"), filters=flt).reset_index(drop=True)
spot = pd.read_parquet(os.path.join(W, "spot.parquet"), filters=flt)
assert N.day.max() < CUT and E.day.max() < CUT and spot.day.max() < CUT
spot = spot.drop_duplicates(["day", "ts"]).sort_values(["day", "ts"])
spot["hm"] = spot.ts.str[11:16]
spot = spot[(spot.hm >= "09:15") & (spot.hm <= "15:29")]
sd = spot.groupby("day").c.agg(first="first", last="last", hi="max", lo="min")
sdays = list(sd.index)
prev = {d: sdays[i - 1] for i, d in enumerate(sdays) if i}

files = {}
for p in glob.glob(os.path.join(H, "fut_*_x_0_*.parquet")):
    d = os.path.basename(p)[:-8].split("_")[-1]
    if d < CUT:                                        # never touch a file of the window or of a sealed session
        files.setdefault(d, p)
_F = {}


def fut_day(day):
    if day not in _F:
        p = files.get(day)
        if p is None:
            _F[day] = None
        else:
            f = pd.read_parquet(p, columns=["datetime", "high", "low", "close"])
            s = (f.datetime.str[11:13].astype(int) * 3600 + f.datetime.str[14:16].astype(int) * 60 + f.datetime.str[17:19].astype(int)) - (9 * 3600 + 15 * 60)
            ok = (s >= 0).to_numpy()
            _F[day] = (s.to_numpy()[ok], np.maximum.accumulate(f.high.to_numpy(float)[ok]), np.minimum.accumulate(f.low.to_numpy(float)[ok]), f.close.to_numpy(float)[ok])
    return _F[day]


def enrich(T, delta):
    rows = []
    for r in T.itertuples():
        fd = fut_day(r.day)
        o = dict(ext=np.nan, gap=np.nan, piv=np.nan, px=np.nan)
        d = 1.0 if r.side == "CE" else -1.0
        if fd is not None:
            s, rh, rl, c = fd
            k = int(np.searchsorted(s, r.i_in - 1, side="right")) - 1          # the last second before the entry
            if k >= 30:
                o["px"] = c[k]
                o["ext"] = (rh[k] - c[k]) if d > 0 else (c[k] - rl[k])
        p = prev.get(r.day)
        if p is not None and r.day in sd.index:
            o["gap"] = (sd.loc[r.day, "first"] - sd.loc[p, "last"]) * d
            if o["px"] == o["px"]:
                # floor pivots from yesterday's spot high / low / close, moved to the future by today's basis at the open
                ph, pl, pc = sd.loc[p, "hi"], sd.loc[p, "lo"], sd.loc[p, "last"]
                P = (ph + pl + pc) / 3.0
                lv = np.array([P - (ph - pl), 2 * P - ph, P, 2 * P - pl, P + (ph - pl)])
                basis = fd[3][0] - sd.loc[r.day, "first"]
                a = (lv + basis - o["px"]) * d
                a = a[a > 0]
                o["piv"] = a.min() if len(a) else np.nan
        rows.append(o)
    X = pd.concat([T, pd.DataFrame(rows)], axis=1)
    X["need10"] = 0.10 * X.e / delta
    X["x10"] = X.ext / X.need10
    X["piv_x10"] = X.piv / X.need10
    return X


rng = np.random.default_rng(7)


def perm_matrix(sub, n=5000):
    r = sub.ret.to_numpy(float)
    R = np.empty((len(r), n))
    for idx in sub.groupby("day").indices.values():
        idx = np.asarray(idx)
        if len(idx) == 1:
            R[idx, :] = r[idx][:, None]
        else:
            R[idx, :] = r[idx][np.argsort(rng.random((len(idx), n)), axis=0)]
    return R


def show(sub, name, mask, R):
    m = np.asarray(mask, bool)
    a, k = sub[m], sub[~m]
    if len(a) < 3:
        print(f"  {name:44s} blocks {len(a)}"); return
    dd = sub.assign(blk=m).groupby(["day", "blk"]).ret.mean().unstack("blk").dropna()
    wins = int((dd[False] > dd[True]).sum()) if len(dd) else 0
    p = float(((m.astype(float) @ R) <= a.ret.sum() + 1e-9).mean())
    # a plain two-sample comparison with the day as the unit (day means of blocked and of kept trades)
    print(f"  {name:44s} blocks {len(a):4d} of {len(sub):4d} on {a.day.nunique():3d} days | blocked: win {100 * (a.ret > 0).mean():3.0f} % mean {a.ret.mean():+6.2f} "
          f"sum {a.ret.sum():+7.0f} | kept: win {100 * (k.ret > 0).mean():3.0f} % mean {k.ret.mean():+6.2f} | days with both: kept better {wins}/{len(dd)} | shuffle p {p:.3f}")


Nx = enrich(N, 0.55)
Nx = Nx[Nx.ext.notna()].reset_index(drop=True)
R = perm_matrix(Nx)
print(f"=== NORMAL days, real c20_9x class per second, model chain: {len(Nx)} trades on {Nx.day.nunique()} sessions {Nx.day.min()}..{Nx.day.max()}, "
      f"win {100 * (Nx.ret > 0).mean():.0f} %, mean {Nx.ret.mean():+.2f} %")
print(" the opening gap")
show(Nx, "WITH the gap (gap > 0)", Nx.gap > 0, R)
show(Nx, "AGAINST the gap (gap < 0)", Nx.gap < 0, R)
for c in (20, 50, 80):
    show(Nx, f"with the gap, gap > {c} pts", Nx.gap > c, R)
print(" room to the day's extreme ahead")
for c in (0.3, 0.5, 0.7, 1.0, 1.5, 2.0):
    show(Nx, f"room < {c} x the +10 % move", Nx.x10 < c, R)
for c in (5, 10, 20, 30):
    show(Nx, f"room < {c} pts", Nx.ext < c, R)
print(" a floor pivot ahead")
for c in (20, 30, 43):
    show(Nx, f"pivot ahead < {c} pts", Nx.piv < c, R)
for c in (0.75, 1.0, 1.25):
    show(Nx, f"pivot ahead < {c} x the +10 % move", Nx.piv_x10 < c, R)
Nx["b"] = pd.cut(Nx.x10, [-9, 0.5, 1, 2, 4, 8, 99])
print(Nx.groupby("b", observed=True).agg(n=("ret", "size"), days=("day", "nunique"), win=("ret", lambda s: round(100 * (s > 0).mean())), mean=("ret", "mean"), sum=("ret", "sum")).round(2).to_string())

Ex = enrich(E, 0.65)
Ex = Ex[Ex.ext.notna()].reset_index(drop=True)
R = perm_matrix(Ex)
print(f"\n=== EXPIRY days, real class per second, real option seconds: {len(Ex)} trades on {Ex.day.nunique()} sessions {Ex.day.min()}..{Ex.day.max()}, "
      f"win {100 * (Ex.ret > 0).mean():.0f} %, mean {Ex.ret.mean():+.2f} %")
print(" room to the day's extreme ahead")
for c in (0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 1.0, 1.5, 2.0):
    show(Ex, f"room < {c} x the +10 % move", Ex.x10 < c, R)
for c in (3, 5, 8, 12, 20):
    show(Ex, f"room < {c} pts", Ex.ext < c, R)
print(" the opening gap")
show(Ex, "WITH the gap (gap > 0)", Ex.gap > 0, R)
Ex["b"] = pd.cut(Ex.x10, [-9, 0.25, 0.5, 0.75, 1, 1.5, 2.5, 4, 8, 99])
print(Ex.groupby("b", observed=True).agg(n=("ret", "size"), days=("day", "nunique"), win=("ret", lambda s: round(100 * (s > 0).mean())), mean=("ret", "mean"), sum=("ret", "sum")).round(2).to_string())
Ex["half"] = np.where(Ex.day < "2026-05-01", "Nov25-Apr26", "May26-Oct26")
for h, g in Ex.groupby("half"):
    g = g.reset_index(drop=True)
    show(g, f"{h}: room < 0.5 x the +10 % move", g.x10 < 0.5, perm_matrix(g, 3000))
# day-level effect: all-in compounding of the day with and without the blocked trades
def day_pct(g):
    return 100.0 * (np.prod(1.0 + g.ret.to_numpy() / 100.0) - 1.0)
a = Ex.groupby("day").apply(day_pct, include_groups=False)
b = Ex[~(Ex.x10 < 0.5)].groupby("day").apply(day_pct, include_groups=False).reindex(a.index).fillna(0.0)
dlt = b - a
print(f" expiry days, own trades compounded all-in: sum of day results {a.sum():+.0f} -> {b.sum():+.0f} with the veto; days better {int((dlt > 1e-9).sum())}, worse {int((dlt < -1e-9).sum())}, same {int((dlt.abs() <= 1e-9).sum())}")
Ex.to_parquet(r"D:\ApexOptions\data\research\16nov\agents\a03_levels\out_s09_expiry.parquet")
Nx.to_parquet(r"D:\ApexOptions\data\research\16nov\agents\a03_levels\out_s09_normal.parquet")
