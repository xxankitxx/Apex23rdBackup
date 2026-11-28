"""hist.py: the INDEPENDENT history tables for agent a03 (sessions strictly BEFORE 19 Oct 2026; nothing from the
discovery window or the sealed sessions is ever read: parquet row filters, and per-day files opened by date).

  normal()  the real c20_9x class stepped per second over broker futures seconds with a model option chain
            (data/research/hist1s/classes_run.parquet, 14 Nov): 393 normal-day trades, 135 sessions, Nov 2025 - Oct 2026
  expiry()  the real class on expiry days with real option seconds (expiry_class.parquet): 639 trades, 48 sessions
  minute()  the champion's pattern on 1-minute bars with a model option, four years (h1/four_years.parquet)

Each row gets, from data known the second (bar) before the entry: px (the future), ext (points to the day's extreme
ahead), gap (the spot's opening gap in the trade's direction), ph/pl/pc (yesterday's spot high, low, close on 1-minute
closes), basis (future minus spot at the open), need10 (0.10 x premium / |delta|, delta 0.55 normal, 0.65 expiry).
Caveat: the per-second files were written before the 15 Nov fastlab fixes (theta unit, gap bridging): use them for
blocked-against-kept comparisons, not for the level of returns."""
import glob
import os
import pickle
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
H = r"D:\ApexOptions\data\research\hist1s"
W = r"D:\ApexOptions\data\research\14nov\work\h1"
CUT = "2026-10-19"
FLT = [("day", "<", CUT)]
_C = {}


def _spot_days():
    if "sd" not in _C:
        spot = pd.read_parquet(os.path.join(W, "spot.parquet"), filters=FLT)
        assert spot.day.max() < CUT
        spot = spot.drop_duplicates(["day", "ts"]).sort_values(["day", "ts"])
        hm = spot.ts.str[11:16]
        spot = spot[(hm >= "09:15") & (hm <= "15:29")]
        sd = spot.groupby("day").c.agg(first="first", last="last", hi="max", lo="min")
        days = list(sd.index)
        _C["sd"] = (sd, {d: days[i - 1] for i, d in enumerate(days) if i})
    return _C["sd"]


def _fut_files():
    out = {}
    for p in glob.glob(os.path.join(H, "fut_*_x_0_*.parquet")):
        d = os.path.basename(p)[:-8].split("_")[-1]
        if d < CUT:                                    # never a file of the window or of a sealed session
            out.setdefault(d, p)
    return out


def _fut_day(p):
    f = pd.read_parquet(p, columns=["datetime", "high", "low", "close"])
    s = (f.datetime.str[11:13].astype(int) * 3600 + f.datetime.str[14:16].astype(int) * 60 + f.datetime.str[17:19].astype(int)) - (9 * 3600 + 15 * 60)
    ok = (s >= 0).to_numpy()
    return s.to_numpy()[ok], np.maximum.accumulate(f.high.to_numpy(float)[ok]), np.minimum.accumulate(f.low.to_numpy(float)[ok]), f.close.to_numpy(float)[ok]


def _enrich_sec(T, delta):
    sd, prev = _spot_days()
    files = _fut_files()
    cache = {}
    rows = []
    for r in T.itertuples():
        o = dict(px=np.nan, ext=np.nan, ext_behind=np.nan, gap=np.nan, ph=np.nan, pl=np.nan, pc=np.nan, basis=np.nan)
        d = 1.0 if r.side == "CE" else -1.0
        if r.day not in cache:
            cache[r.day] = _fut_day(files[r.day]) if r.day in files else None
        fd = cache[r.day]
        if fd is not None:
            s, rh, rl, c = fd
            k = int(np.searchsorted(s, r.i_in - 1, side="right")) - 1
            if k >= 30:
                o["px"] = c[k]
                o["ext"] = (rh[k] - c[k]) if d > 0 else (c[k] - rl[k])
                o["ext_behind"] = (c[k] - rl[k]) if d > 0 else (rh[k] - c[k])
        p = prev.get(r.day)
        if p is not None and r.day in sd.index:
            o["gap"] = (sd.loc[r.day, "first"] - sd.loc[p, "last"]) * d
            o["ph"], o["pl"], o["pc"] = sd.loc[p, "hi"], sd.loc[p, "lo"], sd.loc[p, "last"]
            if fd is not None:
                o["basis"] = fd[3][0] - sd.loc[r.day, "first"]
        rows.append(o)
    X = pd.concat([T.reset_index(drop=True), pd.DataFrame(rows)], axis=1)
    X["d"] = np.where(X.side == "CE", 1.0, -1.0)
    X["need10"] = 0.10 * X.e / delta
    return X


def _cached(name, build):
    p = os.path.join(HERE, f"out_hist_{name}.pkl")
    if os.path.exists(p):
        return pickle.load(open(p, "rb"))
    X = build()
    pickle.dump(X, open(p, "wb"))
    return X


def normal():
    def build():
        T = pd.read_parquet(os.path.join(H, "classes_run.parquet"), filters=FLT)
        assert T.day.max() < CUT
        return _enrich_sec(T[T.book == "c20_9x"], 0.55)
    return _cached("normal", build)


def expiry():
    def build():
        T = pd.read_parquet(os.path.join(H, "expiry_class.parquet"), filters=FLT)
        assert T.day.max() < CUT
        return _enrich_sec(T, 0.65)
    return _cached("expiry", build)


def minute():
    def build():
        T = pd.read_parquet(os.path.join(W, "four_years.parquet"), filters=FLT)
        fut = pd.read_parquet(os.path.join(W, "fut.parquet"), filters=FLT, columns=["ts", "o", "h", "l", "c", "day"])
        assert T.day.max() < CUT and fut.day.max() < CUT
        sd, prev = _spot_days()
        fut = fut.drop_duplicates(["day", "ts"]).sort_values(["day", "ts"])
        fut["b"] = (fut.ts.str[11:13].astype(int) * 60 + fut.ts.str[14:16].astype(int)) - 555
        fut = fut[(fut.b >= 0) & (fut.b < 375)]
        days = sorted(fut.day.unique()); di = {d: i for i, d in enumerate(days)}
        Cc = np.full((len(days), 375), np.nan); Hh = Cc.copy(); Ll = Cc.copy()
        r_, b_ = fut.day.map(di).to_numpy(), fut.b.to_numpy()
        Cc[r_, b_] = fut.c.to_numpy(float); Hh[r_, b_] = fut.h.to_numpy(float); Ll[r_, b_] = fut.l.to_numpy(float)
        Cc = pd.DataFrame(Cc).ffill(axis=1).bfill(axis=1).to_numpy()
        Hh = np.where(np.isfinite(Hh), Hh, Cc); Ll = np.where(np.isfinite(Ll), Ll, Cc)
        RH, RL = np.maximum.accumulate(Hh, axis=1), np.minimum.accumulate(Ll, axis=1)
        T = T[T.day.isin(di)].reset_index(drop=True)
        ri = T.day.map(di).to_numpy(); bi = np.clip(T.b_in.to_numpy(int) - 1, 0, 374)
        d = np.where(T.side == "CE", 1.0, -1.0)
        T["d"] = d
        T["px"] = Cc[ri, bi]
        T["ext"] = np.where(d > 0, RH[ri, bi] - T.px, T.px - RL[ri, bi])
        T["ext_behind"] = np.where(d > 0, T.px - RL[ri, bi], RH[ri, bi] - T.px)
        pv = T.day.map(prev)
        first = T.day.map(sd["first"])
        T["gap"] = (first - pv.map(sd["last"])).to_numpy(float) * d
        T["ph"], T["pl"], T["pc"] = pv.map(sd["hi"]).to_numpy(float), pv.map(sd["lo"]).to_numpy(float), pv.map(sd["last"]).to_numpy(float)
        T["basis"] = Cc[ri, 0] - first.to_numpy(float)
        T["need10"] = 0.10 * T.e / np.where(T.dte == 0, 0.65, 0.55)
        return T
    return _cached("minute", build)


def pivots_ahead(X, shift=0.0):
    """points from the future's price to the nearest floor pivot AHEAD of the trade (S2 S1 P R1 R2 of yesterday's spot,
    moved to the future by the opening basis). shift moves every level by that many points (a placebo)."""
    P = (X.ph + X.pl + X.pc) / 3.0
    rg = X.ph - X.pl
    out = np.full(len(X), np.nan)
    best = np.full(len(X), np.inf)
    for lv in (P - rg, 2 * P - X.ph, P, 2 * P - X.pl, P + rg):
        a = ((lv + X.basis + shift - X.px) * X.d).to_numpy(float)
        best = np.where((a > 0) & (a < best), a, best)
    out = np.where(np.isfinite(best), best, np.nan)
    out[~np.isfinite((X.ph + X.basis + X.px).to_numpy(float))] = np.nan
    return out


def perm_matrix(sub, n=5000, seed=7):
    rng = np.random.default_rng(seed)
    r = sub.ret.to_numpy(float)
    R = np.empty((len(r), n))
    for idx in sub.reset_index(drop=True).groupby("day").indices.values():
        idx = np.asarray(idx)
        if len(idx) == 1:
            R[idx, :] = r[idx][:, None]
        else:
            R[idx, :] = r[idx][np.argsort(rng.random((len(idx), n)), axis=0)]
    return R


def show(sub, name, mask, R, out=None):
    m = np.asarray(mask, bool)
    a, k = sub[m], sub[~m]
    if len(a) < 3:
        print(f"  {name:46s} blocks {len(a)}"); return None
    dd = sub.assign(blk=m).groupby(["day", "blk"]).ret.mean().unstack("blk").dropna()
    wins = int((dd[False] > dd[True]).sum()) if len(dd) else 0
    p = float(((m.astype(float) @ R) <= a.ret.sum() + 1e-9).mean())
    print(f"  {name:46s} blocks {len(a):4d} of {len(sub):4d} on {a.day.nunique():3d} days | blocked: win {100 * (a.ret > 0).mean():3.0f} % mean {a.ret.mean():+6.2f} "
          f"sum {a.ret.sum():+7.0f} | kept: win {100 * (k.ret > 0).mean():3.0f} % mean {k.ret.mean():+6.2f} | days with both: kept better {wins}/{len(dd)} | shuffle p {p:.3f}")
    return dict(n=len(a), days=a.day.nunique(), win=(a.ret > 0).mean(), mean=a.ret.mean(), sum=a.ret.sum(), kept_mean=k.ret.mean(), p=p)


if __name__ == "__main__":
    for nm, fn in (("normal", normal), ("expiry", expiry), ("minute", minute)):
        X = fn()
        print(nm, len(X), "trades", X.day.nunique(), "sessions", X.day.min(), X.day.max(), "| with a price", int(X.px.notna().sum()), "| with yesterday", int(X.ph.notna().sum()))
