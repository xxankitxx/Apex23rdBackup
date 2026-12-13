"""13 Dec: the open-interest MONEY panel, one row a minute, every taped day. Reads research extracts only.

    py -3.13 research/oiregime13dec/panel.py

In : research/itm5dec/out/opt_<day>.npz   per-second quotes, OI, volume of the nearest expiry (29 or so strikes)
     research/oiregime13dec/out/aux_<day>.npz   futures, spot, VIX, signed volume, next expiry, whole-chain OI
     apex.fastlab.load_day(day)           the parity forward and the time to expiry
Out: research/oiregime13dec/out/panel_<day>.npz   every array below on the minute grid (376 rows, 09:15 ... 15:30)
     research/oiregime13dec/out/minute.parquet    the aggregates, one row a day-minute
     research/oiregime13dec/out/strike.parquet    one row a day-minute-strike-side
DATA.md in this folder says what each column means and what is measured against what is modelled.
"""
import glob, os, sys
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from apex import fastlab as FL                                                    # noqa: E402

OUT = os.path.join(ROOT, "research", "oiregime13dec", "out")
OPT = os.path.join(ROOT, "research", "itm5dec", "out")
N, STEP = 22501, 60
IDX = np.arange(0, N, STEP)
M = len(IDX)


def ffill(a):
    """carry the last finite value down axis 0 (causal)"""
    a = np.asarray(a, float)
    ok = np.isfinite(a)
    ix = np.where(ok, np.arange(a.shape[0]).reshape((-1,) + (1,) * (a.ndim - 1)), 0)
    np.maximum.accumulate(ix, axis=0, out=ix)
    out = np.take_along_axis(a, ix, axis=0)
    out[~np.maximum.accumulate(ok, axis=0)] = np.nan
    return out


def minute_sum(a):
    """sum of a per-second array over each minute ENDING at the grid second (row 0 = 0)"""
    c = np.cumsum(np.nan_to_num(a.astype(float)), axis=0)
    s = c[IDX]
    return np.diff(s, axis=0, prepend=s[:1])


def smile_iv(F, T, K, iv_c, iv_p):
    """one implied volatility a strike from the out-of-the-money side; strikes with no quote are filled by a straight
    line in log-moneyness through the four outermost quoted strikes of that wing (slope kept between -4 and +4 vol
    points per unit of log-moneyness beyond what is seen is NOT assumed: the line is the measured wing's own)."""
    k = np.log(K / F)
    iv = np.where(K >= F, iv_c, iv_p)
    alt = np.where(K >= F, iv_p, iv_c)
    iv = np.where(np.isfinite(iv), iv, alt)
    ok = np.isfinite(iv) & (iv > 0.02) & (iv < 3.0)
    out = np.where(ok, iv, np.nan)
    seen = np.where(ok)[0]
    obs = ok.copy()
    if len(seen) < 4:
        return np.full(len(K), np.nan), obs
    out[seen[0]:seen[-1] + 1] = np.interp(k[seen[0]:seen[-1] + 1], k[seen], iv[seen])
    for wing, edge in ((seen[:4], seen[0]), (seen[-4:], seen[-1])):
        b, a = np.polyfit(k[wing], iv[wing], 1)
        far = np.arange(0, edge) if edge == seen[0] else np.arange(edge + 1, len(K))
        if len(far):
            out[far] = np.clip(iv[edge] + b * (k[far] - k[edge]), 0.5 * iv[edge], 4.0 * iv[edge])
    return out, obs


def basis_step(state, key, oi, px):
    """average-cost book of the open interest at one strike and side. state[key] = [oi, cost per unit].
    New open interest comes in at the price of the minute; open interest that goes away leaves at the average cost."""
    st = state.get(key)
    if not (np.isfinite(oi) and np.isfinite(px)):
        return st[1] if st else np.nan
    if st is None or st[0] <= 0 or not np.isfinite(st[1]):
        state[key] = [oi, px]
        return px
    if oi > st[0]:
        st[1] = (st[1] * st[0] + (oi - st[0]) * px) / oi
    st[0] = oi
    return st[1]


def one(day, state, seen_from):
    z = np.load(os.path.join(OPT, f"opt_{day}.npz"), allow_pickle=True)
    a = np.load(os.path.join(OUT, f"aux_{day}.npz"), allow_pickle=True)
    D = FL.load_day(day)
    exp = str(z["expiry"])
    K1 = z["K"].astype(int)
    F = ffill(D["fwd"])[IDX]
    T = np.asarray(D["T"], float)[IDX]
    black = np.asarray(D["black"], bool)[IDX]
    bid, ask, ltp = ffill(z["bid"]), ffill(z["ask"]), ffill(z["ltp"])
    mid1 = np.where((bid > 0) & (ask >= bid), 0.5 * (bid + ask), ltp)[IDX]
    spr1 = np.where((bid > 0) & (ask >= bid), ask - bid, np.nan)[IDX]
    oi1 = ffill(z["oi"])[IDX]
    ttq1 = ffill(z["ttq"])
    vol1 = np.diff(ttq1[IDX], axis=0, prepend=ttq1[IDX][:1])            # NaN until the strike has two readings
    vol1 = np.where(np.isfinite(vol1) & (vol1 >= 0), vol1, 0.0)
    tbq1, tsq1, avg1 = ffill(z["tbq"])[IDX], ffill(z["tsq"])[IDX], ffill(z["avg"])[IDX]
    KC = a["KC"].astype(int)
    K = np.array(sorted(set(KC) | set(K1)))
    kx = {k: j for j, k in enumerate(K)}
    j1 = np.array([kx[k] for k in K1])
    nk = len(K)
    # ── open interest: the tape where it has the strike, the whole-chain snapshot elsewhere (as of the minute) ──
    oi = np.full((M, nk, 2), np.nan)
    src = np.zeros((M, nk, 2), np.int8)                       # 1 tape (per second), 2 chain snapshot (about 90 s)
    ct, coi = a["ct"], a["coi"]
    if len(ct):
        pos = np.searchsorted(ct, IDX, side="right") - 1
        jc = np.array([kx[k] for k in KC])
        got = pos >= 0
        oi[np.ix_(got, jc)] = coi[pos[got]]
        src[np.ix_(got, jc)] = np.where(np.isfinite(coi[pos[got]]), 2, 0)
        chain_age = np.where(got, IDX - ct[np.maximum(pos, 0)], np.nan)
    else:
        chain_age = np.full(M, np.nan)
    t1 = np.isfinite(oi1)
    sub = oi[:, j1]
    sub[t1] = oi1[t1]
    oi[:, j1] = sub
    s1 = src[:, j1]
    s1[t1] = 1
    src[:, j1] = s1
    # ── prices: quoted where on tape, Black-76 on the fitted smile elsewhere ──
    px = np.full((M, nk, 2), np.nan)
    quoted = np.zeros((M, nk, 2), bool)
    px[:, j1] = mid1
    quoted[:, j1] = np.isfinite(mid1)
    iv = np.full((M, nk), np.nan)
    delta = np.full((M, nk, 2), np.nan)
    gamma = np.full((M, nk), np.nan)
    Kf = K.astype(float)
    for m in range(M):
        if not np.isfinite(F[m]):
            continue
        ivc = np.full(nk, np.nan)
        ivp = np.full(nk, np.nan)
        ivc[j1] = FL.iv_of(F[m], K1.astype(float), T[m], mid1[m, :, 0], True)
        ivp[j1] = FL.iv_of(F[m], K1.astype(float), T[m], mid1[m, :, 1], False)
        s, _ = smile_iv(F[m], T[m], Kf, ivc, ivp)
        if not np.isfinite(s).any():
            continue
        iv[m] = s
        dc, g, _ = FL.greeks(F[m], Kf, T[m], s, True)
        delta[m, :, 0], delta[m, :, 1], gamma[m] = dc, dc - 1.0, g
        mc, mp = FL.b76(F[m], Kf, T[m], s, True), FL.b76(F[m], Kf, T[m], s, False)
        px[m, :, 0] = np.where(np.isfinite(px[m, :, 0]), px[m, :, 0], mc)
        px[m, :, 1] = np.where(np.isfinite(px[m, :, 1]), px[m, :, 1], mp)
    intr = np.stack([np.maximum(F[:, None] - Kf[None], 0), np.maximum(Kf[None] - F[:, None], 0)], axis=2)
    worth = oi * px                                           # rupees: what the open contracts are worth at the mid
    iworth = oi * intr                                        # the in-the-money part of it
    # ── the writers' book: average price the standing open interest was put on at ──
    cost = np.full((M, nk, 2), np.nan)
    for j in range(nk):
        for s in range(2):
            key = (exp, int(K[j]), s)
            if key not in seen_from and np.isfinite(oi[:, j, s]).any():
                seen_from[key] = day
            for m in range(M):
                cost[m, j, s] = basis_step(state, key, oi[m, j, s], px[m, j, s])
    wpnl = oi * (cost - px)                                   # writers' gain (+) or loss (-) on the standing book, rupees
    doi = np.diff(oi, axis=0, prepend=oi[:1])
    money_in = np.nancumsum(np.nan_to_num(doi * px), axis=0)  # rupees of premium attached to the day's net OI change
    # ── signed volume, resting orders (tape strikes only) ──
    def lift(x):
        o = np.full((M, nk, 2), np.nan)
        o[:, j1] = x
        return o
    ak = {int(k): j for j, k in enumerate(a["K1"])}
    sel = np.array([ak.get(int(k), -1) for k in K1])
    def sgn(name):
        v = minute_sum(a[name])
        o = np.zeros((M, len(K1), 2))
        o[:, sel >= 0] = v[:, sel[sel >= 0]]
        return lift(o)
    buy, sell, midv = sgn("obuy"), sgn("osell"), sgn("omidv")
    vol, tbq, tsq, avg, spr = lift(vol1), lift(tbq1), lift(tsq1), lift(avg1), lift(spr1)
    # ── aggregates ──
    o0 = np.nan_to_num(oi)
    X = np.arange(K[0], K[-1] + 1, 10.0)
    pain = (o0[:, None, :, 0] * np.maximum(X[None, :, None] - Kf[None, None, :], 0)).sum(2) + \
           (o0[:, None, :, 1] * np.maximum(Kf[None, None, :] - X[None, :, None], 0)).sum(2)          # [M, X]
    maxpain = X[np.argmin(pain, axis=1)]
    pain_min = pain.min(axis=1)
    below = Kf[None] < F[:, None]
    itm_c = (o0[:, :, 0] * below).sum(1)                       # call OI already in the money
    itm_p = (o0[:, :, 1] * ~below).sum(1)
    pain_now = np.nan_to_num(iworth).sum((1, 2))
    g0 = np.nan_to_num(gamma)
    d0 = np.nan_to_num(delta)
    agg = dict(
        F=F, T_years=T, blackout=black, after_gap=black | np.roll(black, 1) | np.roll(black, 2), chain_age_s=chain_age,
        oi_call=o0[:, :, 0].sum(1), oi_put=o0[:, :, 1].sum(1),
        worth_call=np.nan_to_num(worth[:, :, 0]).sum(1), worth_put=np.nan_to_num(worth[:, :, 1]).sum(1),
        intr_call=np.nan_to_num(iworth[:, :, 0]).sum(1), intr_put=np.nan_to_num(iworth[:, :, 1]).sum(1),
        worth_call_quoted=np.nan_to_num(np.where(quoted[:, :, 0], worth[:, :, 0], 0)).sum(1),
        worth_put_quoted=np.nan_to_num(np.where(quoted[:, :, 1], worth[:, :, 1], 0)).sum(1),
        maxpain=maxpain, pain_min=pain_min, pain_now=pain_now,
        pain_slope=itm_c - itm_p,                             # rupees a point the writers as a body lose (+) if the index settles higher
        delta_call=(o0[:, :, 0] * d0[:, :, 0]).sum(1), delta_put=(o0[:, :, 1] * d0[:, :, 1]).sum(1),
        gamma_call=(o0[:, :, 0] * g0).sum(1), gamma_put=(o0[:, :, 1] * g0).sum(1),
        wpnl_call=np.nan_to_num(wpnl[:, :, 0]).sum(1), wpnl_put=np.nan_to_num(wpnl[:, :, 1]).sum(1),
        money_in_call=money_in[:, :, 0].sum(1), money_in_put=money_in[:, :, 1].sum(1),
        vol_call=np.nan_to_num(vol[:, :, 0]).sum(1), vol_put=np.nan_to_num(vol[:, :, 1]).sum(1),
        buy_call=np.nan_to_num(buy[:, :, 0]).sum(1), sell_call=np.nan_to_num(sell[:, :, 0]).sum(1),
        buy_put=np.nan_to_num(buy[:, :, 1]).sum(1), sell_put=np.nan_to_num(sell[:, :, 1]).sum(1),
    )
    # walls: the biggest standing call OI at or above the forward, the biggest put OI at or below it (whole chain)
    for nm, s, side in (("cwall", 0, 1), ("pwall", 1, -1)):
        o = np.where((Kf[None] - F[:, None]) * side >= 0, o0[:, :, s], -1)
        j = o.argmax(1)
        r = np.arange(M)
        agg[nm + "_K"] = np.where(o.max(1) > 0, Kf[j], np.nan)
        agg[nm + "_oi"] = o0[r, j, s]
        agg[nm + "_worth"] = np.nan_to_num(worth[r, j, s])
        agg[nm + "_cost"] = cost[r, j, s]
        agg[nm + "_dist"] = (agg[nm + "_K"] - F) * side
        w = o0[:, :, s]
        agg[nm[0] + "_centroid"] = (w * Kf[None]).sum(1) / np.where(w.sum(1) > 0, w.sum(1), np.nan)
    # futures and the cash index
    fut = ffill(a["fut"])
    fm = np.where((fut[:, 1] > 0) & (fut[:, 3] >= fut[:, 1]), 0.5 * (fut[:, 1] + fut[:, 3]), fut[:, 0])[IDX]
    spot, vix = ffill(a["spot"])[IDX], ffill(a["vix"])[IDX]
    fttq = np.nan_to_num(fut[IDX, 7])
    agg.update(fut=fm, fut_ltp=fut[IDX, 0], fut_vwap=fut[IDX, 5], fut_oi=fut[IDX, 6], fut_tbq=fut[IDX, 8], fut_tsq=fut[IDX, 9],
               fut_vol=np.diff(fttq, prepend=fttq[:1]), fut_buy=minute_sum(a["fbuy"]), fut_sell=minute_sum(a["fsell"]),
               fut_midv=minute_sum(a["fmidv"]), spot=spot, vix=vix, basis=fm - spot, fwd_minus_spot=F - spot)
    # the next expiry (13 or so strikes around the money)
    K2 = a["K2"].astype(int)
    if len(K2):
        b2, a2 = ffill(a["bid2"]), ffill(a["ask2"])
        mid2 = np.where((b2 > 0) & (a2 >= b2), 0.5 * (b2 + a2), ffill(a["ltp2"]))[IDX]
        oi2 = ffill(a["oi2"])[IDX]
        t2 = ffill(a["ttq2"])[IDX]
        e2 = str(a["exp2"])
        cost2 = np.full(oi2.shape, np.nan)
        for j in range(len(K2)):
            for s in range(2):
                key = (e2, int(K2[j]), s)
                if key not in seen_from and np.isfinite(oi2[:, j, s]).any():
                    seen_from[key] = day
                for m in range(M):
                    cost2[m, j, s] = basis_step(state, key, oi2[m, j, s], mid2[m, j, s])
        agg.update(oi2_call=np.nan_to_num(oi2[:, :, 0]).sum(1), oi2_put=np.nan_to_num(oi2[:, :, 1]).sum(1),
                   worth2_call=np.nan_to_num(oi2[:, :, 0] * mid2[:, :, 0]).sum(1),
                   worth2_put=np.nan_to_num(oi2[:, :, 1] * mid2[:, :, 1]).sum(1))
    else:
        mid2 = oi2 = t2 = cost2 = np.zeros((M, 0, 2))
        e2 = ""
    first_seen = np.array([[seen_from.get((exp, int(k), s), "") for s in range(2)] for k in K])
    np.savez_compressed(os.path.join(OUT, f"panel_{day}.npz"), day=day, expiry=exp, expiry_day=bool(D["dte0"]), sec=IDX,
                        K=K, K_tape=K1, oi=oi, oi_src=src, px=px, quoted=quoted, iv=iv, delta=delta, gamma=gamma,
                        intrinsic=intr, worth=worth, intrinsic_worth=iworth, cost=cost, writer_pnl=wpnl, money_in=money_in,
                        vol=vol, buy=buy, sell=sell, midvol=midv, tbq=tbq, tsq=tsq, day_vwap=avg, spread=spr,
                        pain_X=X, pain=pain, first_seen=first_seen,
                        expiry2=e2, K2=K2, oi2=oi2, px2=mid2, ttq2=t2, cost2=cost2,
                        **{"agg_" + k: v for k, v in agg.items()})
    dfm = pd.DataFrame(agg)
    dfm.insert(0, "minute", np.arange(M))
    dfm.insert(0, "day", day)
    dfm["expiry"] = exp
    dfm["expiry_day"] = bool(D["dte0"])
    mm, kk, ss = np.meshgrid(np.arange(M), K, np.arange(2), indexing="ij")
    dfs = pd.DataFrame(dict(day=day, minute=mm.ravel().astype(np.int16), K=kk.ravel().astype(np.int32), side=ss.ravel().astype(np.int8),
                            oi=oi.ravel(), oi_src=src.ravel(), px=px.ravel().astype(np.float32), quoted=quoted.ravel(),
                            iv=np.repeat(iv[:, :, None], 2, 2).ravel().astype(np.float32), delta=delta.ravel().astype(np.float32),
                            gamma=np.repeat(gamma[:, :, None], 2, 2).ravel().astype(np.float32),
                            cost=cost.ravel().astype(np.float32), money_in=money_in.ravel(),
                            vol=vol.ravel(), buy=buy.ravel(), sell=sell.ravel(), midvol=midv.ravel(),
                            tbq=tbq.ravel(), tsq=tsq.ravel(), spread=spr.ravel().astype(np.float32)))
    dfs = dfs[np.isfinite(dfs.oi)]
    return dfm, dfs


if __name__ == "__main__":
    days = sorted(os.path.basename(p)[4:14] for p in glob.glob(os.path.join(OUT, "aux_*.npz")))
    state, seen_from, A, B = {}, {}, [], []
    for d in days:
        m, s = one(d, state, seen_from)
        A.append(m)
        B.append(s)
        print(d, len(m), len(s), f"F {m.F.iloc[1]:.0f}->{m.F.iloc[-1]:.0f}  maxpain {m.maxpain.iloc[-1]:.0f}  "
              f"worth C {m.worth_call.iloc[-1] / 1e7:,.0f} cr P {m.worth_put.iloc[-1] / 1e7:,.0f} cr", flush=True)
    pd.concat(A).to_parquet(os.path.join(OUT, "minute.parquet"))
    pd.concat(B).to_parquet(os.path.join(OUT, "strike.parquet"))
