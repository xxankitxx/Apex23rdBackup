"""sisters / gen_lib: the sister-index entry families as arena signals. Each reads ctx["M"] (the per-minute captured
inputs, decision second i = 60 m + 59) through scr.feats, which uses rows <= m only. Sessions without M -> [].
Ladders: "A" = the harness default for the day type; "B", "C" = the shorter ladders of tab.LAD."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\sisters")
import os
import numpy as np, pandas as pd
import scr

LAD = {"N": {"A": {}, "B": dict(hold=1800, trail=25.0, sl=0.12), "C": dict(hold=900, trail=15.0, sl=0.10, floor="pex")},
       "E": {"A": {}, "B": dict(hold=1800, trail=25.0), "C": dict(hold=600, trail=15.0, sl=0.10)}}


def _edges(g, up, dn, gap, tag, ex, tmin=5, tmax=344, side_up="CE", side_dn="PE"):
    out = []; last = {1: -999, -1: -999}
    mins = g.minute.to_numpy()
    for sg, m in ((1, up), (-1, dn)):
        m = np.asarray(m, bool)
        prev = np.r_[False, m[:-1]]
        for j in np.flatnonzero(m & ~prev):
            mi = int(mins[j])
            if mi < tmin or mi > tmax or mi - last[sg] < gap:
                continue
            out.append((60 * mi + 59, side_up if sg > 0 else side_dn, tag, dict(ex)))
            last[sg] = mi
    return sorted(out, key=lambda x: x[0])


WX = "D:/ApexOptions/data/research/hist_wx"


def _grid(df, what):
    """the minute closes of one instrument, minute index 0 = 09:15 bar (s44_wxfeat.minute_grid's rule)."""
    g = df[df.what == what]
    out = np.full(375, np.nan)
    if not len(g):
        return out
    t = pd.to_datetime(g.datetime)
    m = ((t.dt.hour * 60 + t.dt.minute) - 555).to_numpy()
    ok = (m >= 0) & (m < 375)
    out[m[ok]] = g["close"].to_numpy(float)[ok]
    return pd.Series(out).ffill().to_numpy()


def raw_M(ctx):
    """when the harness has no per-minute inputs for a session (the recorded window: s44_wxfeat cannot build them for
    tape sessions), rebuild the few this theme uses from the same captured minute bars (hist_wx/<day>.parquet, read
    only) and the session's own per-second future, exactly as s44_wxfeat builds them. None when no bars exist."""
    p = os.path.join(WX, f"{ctx['day']}.parquet")
    if not os.path.exists(p):
        return None
    wx = pd.read_parquet(p, columns=["datetime", "close", "what"])
    D = ctx["D"]; fs = D["fs"]
    mins = np.arange(5, 345); rows = mins * 60 + 59
    f = fs[rows]
    X = pd.DataFrame({"day": ctx["day"], "minute": mins, "i": rows})
    X["f_mom1"] = f - fs[np.maximum(rows - 60, 0)]
    X["f_from_open"] = f - fs[np.isfinite(fs)][0]
    F0 = np.where(np.isfinite(f), f, np.nan)
    for s_ in ("BANKNIFTY", "FINNIFTY"):
        ls = np.log(_grid(wx, "fut:" + s_))
        d1 = np.full(len(ls), np.nan); d1[1:] = ls[1:] - ls[:-1]
        X[f"sis_{s_[:3].lower()}1"] = F0 * d1[mins]
    X["c_em"] = ctx["meta"]["em"]
    return X


def prep(ctx):
    M = ctx.get("M")
    if M is None or not len(M):
        M = raw_M(ctx)
        if M is None:
            return None
    return scr.feats(M)


def zfeats(g):
    """nifty and banknifty W-min moves in their own sigma units (sigma = the last 60 one-minute moves), and the 30-min
    correlation of their one-minute moves. Rows <= m only."""
    n1 = g.f_mom1.fillna(0.0); b1 = g.sis_ban1.fillna(0.0)
    sn = n1.rolling(60, min_periods=20).std(); sb = b1.rolling(60, min_periods=20).std()
    for k in (15, 20):
        g[f"zn{k}"] = (g.npath - g.npath.shift(k)) / (sn * np.sqrt(k))
        g[f"zb{k}"] = (g.bpath - g.bpath.shift(k)) / (sb * np.sqrt(k))
    return g


def follow(ctx, W, z, cond=None, q=0.6, c0=0.5, lad="A", gap=20, tag="follow", tmin=None):
    """buy in the direction of a W-min nifty move of z day-sigmas (c_em). cond: None (price only), "bn_along"
    (banknifty moved the same way by at least q x nifty's move, each in its own sigma units), "corr" (30-min
    correlation of one-minute moves above c0)."""
    g = prep(ctx)
    if g is None:
        return []
    g = zfeats(g)
    typ = "E" if ctx["D"]["dte0"] else "N"
    mv = g.npath - g.npath.shift(W)
    up = (mv >= z * g.c_em).to_numpy().copy(); dn = (mv <= -z * g.c_em).to_numpy().copy()
    if cond == "bn_along":
        zb, zn = g[f"zb{W}"], g[f"zn{W}"]
        k = ((zb.abs() >= q * zn.abs()) & (np.sign(zb) == np.sign(zn))).to_numpy()
        up &= k; dn &= k
    elif cond == "corr":
        k = (g.corr30 > c0).to_numpy()
        up &= k; dn &= k
    return _edges(g, up, dn, gap, tag, LAD[typ][lad], tmin=max(25, W + 5) if tmin is None else tmin)
