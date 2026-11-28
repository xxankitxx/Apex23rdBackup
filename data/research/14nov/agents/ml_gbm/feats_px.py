"""ml_gbm price-only inputs, one row per decision second i = 60 m + 59 (m = 5..344); every value reads rows <= i.
Moves are in day-sigmas (meta em) so one model serves calm and wild sessions. Works on every session (M or not)."""
import numpy as np, pandas as pd

MINS = np.arange(5, 345)
I = 60 * MINS + 59


def _ff(a):
    return pd.Series(a).ffill().bfill().to_numpy()


def px_feats(ctx):
    D, X, meta = ctx["D"], ctx["X"], ctx["meta"]
    fs = _ff(D["fs"])
    em = float(meta["em"]) if meta.get("em") else np.nan
    f = fs[I]
    o = {"i": I, "minute": MINS}
    for L, k in ((60, "m1"), (300, "m5"), (900, "m15"), (1800, "m30"), (3600, "m60")):
        o[k] = X[f"mom{L}"][I] / em
    o["acc5"] = (2 * X["mom300"][I] - X["mom600"][I]) / em          # second difference: the move's acceleration
    o["acc15"] = (2 * X["mom900"][I] - X["mom1800"][I]) / em
    o["acc1"] = (2 * X["mom60"][I] - (fs[I] - fs[np.maximum(I - 120, 0)])) / em
    for W, k in ((300, "pos5"), (1200, "pos20"), (3600, "pos60")):
        hi, lo = X[f"hi{W}"][I], X[f"lo{W}"][I]
        r = hi - lo
        o[k] = np.where(r > 0, (f - lo) / np.where(r > 0, r, 1) - 0.5, 0.0)
        o[f"rng{W // 60}"] = r / em
    for W, k in ((300, "er5"), (1200, "er20"), (3600, "er60")):
        o[k] = X[f"er{W}"][I]
    dhi = np.maximum.accumulate(fs); dlo = np.minimum.accumulate(fs)
    o["dpos"] = np.where(dhi[I] - dlo[I] > 0, (f - dlo[I]) / np.where(dhi[I] - dlo[I] > 0, dhi[I] - dlo[I], 1) - 0.5, 0.0)
    o["drng"] = (dhi[I] - dlo[I]) / em
    o["dhi"] = (f - dhi[I]) / em
    o["dlo"] = (f - dlo[I]) / em
    # minutes since the day's high / low were set
    s = np.arange(len(fs))
    ihi = np.maximum.accumulate(np.where(fs >= dhi, s, 0)); ilo = np.maximum.accumulate(np.where(fs <= dlo, s, 0))
    o["age_hi"] = (I - ihi[I]) / 60.0; o["age_lo"] = (I - ilo[I]) / 60.0
    op = meta["open"]; gap = meta["gap"] if meta.get("gap") is not None else 0.0
    o["from_open"] = (f - op) / em
    o["gap"] = np.full(len(I), gap / em)
    o["from_pc"] = (f - (op - gap)) / em
    sh = (op - gap - meta["pc"]) if meta.get("pc") else 0.0
    o["vs_ph"] = (f - (meta["ph"] + sh)) / em if meta.get("ph") else np.full(len(I), np.nan)
    o["vs_pl"] = (f - (meta["pl"] + sh)) / em if meta.get("pl") else np.full(len(I), np.nan)
    # the 15-minute opening range (known from minute 15)
    orh, orl = np.nanmax(fs[:900]), np.nanmin(fs[:900])
    ok = MINS >= 15
    o["or_up"] = np.where(ok, (f - orh) / em, np.nan); o["or_dn"] = np.where(ok, (f - orl) / em, np.nan)
    # realised volatility of one-minute moves against the day's sigma (per-day scale)
    r1 = np.diff(np.r_[fs[59], f])
    sq = pd.Series(r1 ** 2)
    for w in (5, 15, 60):
        o[f"rv{w}"] = np.sqrt(sq.rolling(w, min_periods=1).mean().to_numpy() * 375.0) / em
    o["dev20"] = (f - pd.Series(f).rolling(20, min_periods=1).mean().to_numpy()) / em
    o["dte"] = np.full(len(I), float(D["dte"]))
    o["iv"] = np.full(len(I), float(D["iv"]))
    o["Tdays"] = D["T"][I] * 365.0
    o["em"] = np.full(len(I), em)
    o["rv20_iv"] = np.full(len(I), float(meta["rv20"]) / float(D["iv"]) if meta.get("rv20") and D["iv"] else np.nan)
    return pd.DataFrame(o)


PX_COLS = None  # filled lazily by learn.py
