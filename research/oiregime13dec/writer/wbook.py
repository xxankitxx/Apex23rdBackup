"""13 Dec, writer angle: the per-minute WRITERS' BOOK state for every taped day. Reads out/panel_<day>.npz only.

    py -3.13 research/oiregime13dec/writer/wbook.py

Out (this folder): state.parquet  one row a day-minute, every causal state variable plus the standard outcomes
                   mmap.parquet   the moneyness map: rupee worth / intrinsic / time value by z-bin, side, day, minute
                   pmap.parquet   the same by points from the forward (100-point bins)
Formulas are in findings.md.  NEAR = strikes within 400 points of the forward (all on tape, so quoted prices).
"""
import glob, os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "out")
DISC_END = "2026-11-20"
ZB = np.array([-np.inf, -3, -2, -1, -0.5, 0, 0.5, 1, 2, 3, np.inf])
PB = np.array([-np.inf, -500, -400, -300, -200, -100, 0, 100, 200, 300, 400, 500, np.inf])
NEAR = 400.0


def days():
    return sorted(os.path.basename(p)[6:16] for p in glob.glob(os.path.join(OUT, "panel_*.npz")))


def load(day):
    return np.load(os.path.join(OUT, f"panel_{day}.npz"), allow_pickle=True)


def fwd_outcomes(F):
    """move_h, range_30, eff_30 on one day's minute series (NaN where the window runs off the day)"""
    n = len(F)
    o = {}
    for h in (5, 15, 30, 60):
        v = np.full(n, np.nan)
        v[:n - h] = F[h:] - F[:n - h]
        o[f"move_{h}"] = v
    r, e = np.full(n, np.nan), np.full(n, np.nan)
    ad = np.abs(np.diff(F))
    for m in range(n - 30):
        w = F[m:m + 31]
        if np.isfinite(w).all():
            r[m] = w.max() - w.min()
            s = ad[m:m + 30].sum()
            e[m] = abs(w[-1] - w[0]) / s if s > 0 else np.nan
    o["range_30"], o["eff_30"] = r, e
    return o


def one(day):
    p = load(day)
    K = p["K"].astype(float)
    F, T = p["agg_F"], p["agg_T_years"]
    M = len(F)
    oi, px, cost, delta, iv = p["oi"], p["px"], p["cost"], p["delta"], p["iv"]
    o0 = np.nan_to_num(oi)
    intr = p["intrinsic"]
    gap = p["agg_after_gap"].astype(bool)
    # at-the-money volatility: linear in strike at the forward
    iv_atm = np.array([np.interp(F[m], K[np.isfinite(iv[m])], iv[m][np.isfinite(iv[m])])
                       if np.isfinite(F[m]) and np.isfinite(iv[m]).sum() > 3 else np.nan for m in range(M)])
    sig = iv_atm * F * np.sqrt(np.maximum(T, 0))                      # expected remaining move, index points (1 sd)
    z = np.log(K[None] / F[:, None]) / (iv_atm * np.sqrt(np.maximum(T, 1e-9)))[:, None]
    pts = K[None] - F[:, None]
    worth = np.nan_to_num(oi * px)
    iw = np.nan_to_num(oi * intr)
    tv = worth - iw
    near = np.abs(pts) <= NEAR
    quoted = p["quoted"]
    # ── moneyness maps ──
    rows_z, rows_p = [], []
    zb = np.digitize(z, ZB[1:-1])                                     # 0..9
    pb = np.digitize(pts, PB[1:-1])                                   # 0..11
    for s in (0, 1):
        for b in range(len(ZB) - 1):
            sel = (zb == b) & np.isfinite(z)
            rows_z.append(pd.DataFrame(dict(day=day, minute=np.arange(M), side=s, zbin=b,
                                            oi=(o0[:, :, s] * sel).sum(1), worth=(worth[:, :, s] * sel).sum(1),
                                            intr=(iw[:, :, s] * sel).sum(1), tv=(tv[:, :, s] * sel).sum(1))))
        for b in range(len(PB) - 1):
            sel = (pb == b) & np.isfinite(pts)
            rows_p.append(pd.DataFrame(dict(day=day, minute=np.arange(M), side=s, pbin=b,
                                            oi=(o0[:, :, s] * sel).sum(1), worth=(worth[:, :, s] * sel).sum(1),
                                            intr=(iw[:, :, s] * sel).sum(1), tv=(tv[:, :, s] * sel).sum(1))))
    # ── the writers' book ──
    d = dict(day=day, minute=np.arange(M), F=F, T_years=T, expiry_day=bool(p["expiry_day"]), after_gap=gap,
             iv_atm=iv_atm, sig_rem=sig, hours_left=T * 365 * 24)
    ok = np.isfinite(oi) & np.isfinite(px) & np.isfinite(cost)
    prem = np.where(ok, oi * cost, 0.0)                               # premium collected on the standing book, rupees
    mtm = np.where(ok, oi * (cost - px), 0.0)                         # writers' gain (+) / loss (-), rupees
    uw = ok & (px > cost)                                             # this strike's book is under water
    dl = np.abs(np.nan_to_num(delta))
    be = np.stack([K[None] + cost[:, :, 0], K[None] - cost[:, :, 1]], 2)   # settlement breakeven of each strike's book
    breached = np.stack([be[:, :, 0] < F[:, None], be[:, :, 1] > F[:, None]], 2) & ok
    for s, nm in ((0, "c"), (1, "p")):
        for tag, sel in (("", np.ones_like(near)), ("n", near)):
            C = (prem[:, :, s] * sel).sum(1)
            d[f"prem_{nm}{tag}"] = C
            d[f"wpnl_{nm}{tag}"] = (mtm[:, :, s] * sel).sum(1)
            d[f"uw_{nm}{tag}"] = (-mtm[:, :, s] * uw[:, :, s] * sel).sum(1)          # rupees under water (gross, >=0)
            d[f"stress_{nm}{tag}"] = np.where(C > 0, -d[f"wpnl_{nm}{tag}"] / np.where(C > 0, C, 1), np.nan)
            d[f"uwdelta_{nm}{tag}"] = (o0[:, :, s] * dl[:, :, s] * uw[:, :, s] * sel).sum(1)   # rupees a point, losing books
            d[f"uwshare_{nm}{tag}"] = (o0[:, :, s] * uw[:, :, s] * sel).sum(1) / np.maximum((o0[:, :, s] * ok[:, :, s] * sel).sum(1), 1)
            d[f"brshare_{nm}{tag}"] = (o0[:, :, s] * breached[:, :, s] * sel).sum(1) / np.maximum((o0[:, :, s] * ok[:, :, s] * sel).sum(1), 1)
        w = o0[:, :, s] * ok[:, :, s] * near
        d[f"be_{nm}n"] = (w * np.nan_to_num(be[:, :, s])).sum(1) / np.where(w.sum(1) > 0, w.sum(1), np.nan)     # OI-weighted breakeven level
        d[f"worth_{nm}"] = worth[:, :, s].sum(1)
        d[f"intr_{nm}"] = iw[:, :, s].sum(1)
        d[f"tv_{nm}"] = tv[:, :, s].sum(1)
        d[f"oi_{nm}n"] = (o0[:, :, s] * near).sum(1)
        d[f"oi_{nm}"] = o0[:, :, s].sum(1)
        d[f"quoted_share_{nm}"] = (worth[:, :, s] * quoted[:, :, s]).sum(1) / np.maximum(worth[:, :, s].sum(1), 1)
        # flows: this minute's net OI change, near strikes, in units and in rupees of premium (dOI x price)
        doi = np.diff(oi[:, :, s], axis=0, prepend=oi[:1, :, s])
        doi = np.where(np.isfinite(doi), doi, 0.0)
        fl_u = (doi * near).sum(1)
        fl_r = (doi * np.nan_to_num(px[:, :, s]) * near).sum(1)
        fl_d = (doi * dl[:, :, s] * near).sum(1)                       # delta-weighted units: rupees a point added
        for nm2, v in (("flu", fl_u), ("flr", fl_r), ("fld", fl_d)):
            v = np.where(gap, 0.0, v)
            d[f"{nm2}_{nm}"] = v
            for w_ in (15, 30):
                d[f"{nm2}{w_}_{nm}"] = pd.Series(v).rolling(w_, min_periods=w_).sum().values
        d[f"centroid_{nm}"] = p[f"agg_{nm}_centroid"]
        wn = o0[:, :, s]
        d[f"wallK_{nm}"] = p[f"agg_{nm}wall_K"]
        d[f"wall_oi_{nm}"] = p[f"agg_{nm}wall_oi"]
    d["gap30"] = pd.Series(gap.astype(float)).rolling(30, min_periods=1).sum().values > 0
    # writers' pressure index
    d["wpi"] = d["uwdelta_c"] - d["uwdelta_p"]                        # rupees a point: + = losing call books dominate
    d["wpi_n"] = d["uwdelta_cn"] - d["uwdelta_pn"]
    d["stress_diff_n"] = (d["uw_cn"] - d["uw_pn"]) / np.maximum(d["prem_cn"] + d["prem_pn"], 1)
    # ── settlement pain ──
    X, pain = p["pain_X"], p["pain"]
    d["maxpain"] = p["agg_maxpain"]
    d["pain_min"] = p["agg_pain_min"]
    d["pain_now"] = p["agg_pain_now"]
    d["pain_slope"] = p["agg_pain_slope"]
    pf = lambda x: np.array([np.interp(x[m], X, pain[m]) if np.isfinite(x[m]) else np.nan for m in range(M)])
    h = 50.0
    d["pain_curv"] = (pf(F + h) + pf(F - h) - 2 * pf(F)) / h ** 2     # rupees per point squared = OI standing within 50 pts / 50
    d["mp_gap"] = F - d["maxpain"]                                    # points the forward sits above max pain
    d["mp_gap_sig"] = d["mp_gap"] / np.maximum(sig, 5.0)
    d["pain_excess"] = d["pain_now"] - d["pain_min"]
    d.update(fwd_outcomes(F))
    df = pd.DataFrame(d)
    df["F_open"] = df.F.dropna().iloc[0]
    df["disc"] = day <= DISC_END
    return df, pd.concat(rows_z), pd.concat(rows_p)


if __name__ == "__main__":
    A, B, C = [], [], []
    for dday in days():
        a, b, c = one(dday)
        A.append(a); B.append(b); C.append(c)
        print(dday, f"sig0 {a.sig_rem.iloc[5]:.0f}  stress c {a.stress_cn.iloc[-1]:+.2f} p {a.stress_pn.iloc[-1]:+.2f}  wpi {a.wpi_n.iloc[-1]/1e5:+.1f} lakh/pt", flush=True)
    pd.concat(A).to_parquet(os.path.join(HERE, "state.parquet"))
    pd.concat(B).to_parquet(os.path.join(HERE, "mmap.parquet"))
    pd.concat(C).to_parquet(os.path.join(HERE, "pmap.parquet"))
