"""13 Dec, flow step 3: resting liquidity and premium response at the walls.

    py -3.13 research/oiregime13dec/flow/s3_walls.py

Premium-response residual of a strike and side over one minute (rupees per unit):
    res = d(px) - delta*dF - 0.5*gamma*dF^2 - theta*dt        (delta, gamma, theta at the START of the minute, Black-76)
Because F is the put-call-parity forward, the call and the put of one strike have the SAME residual up to quote noise:
it is that strike's implied-volatility change in rupees. So the residual cannot say 'calls held up, puts held down' at
one strike; what it can say is which STRIKES were bid or offered. Each minute and side the common volatility shift is
taken out:  res_K = a * vega_K + e_K  (least squares through the origin over quoted strikes within 10 steps, px >= 1).
e_K = strike-specific residual: > 0 premium held UP at that strike (demand), < 0 held DOWN (supply).
Writes out/resid_<day>.npz (res, e, a) and out/approach.parquet (one row an approach episode).

Approach episode (frozen before any outcome was looked at): call wall = minute.parquet cwall_K, on tape, unchanged for
15 minutes, 0 < K - F <= 75 points, F up >= 10 points over the last 15 minutes, minute 20..345, first minute after
30 minutes without the condition. Put wall mirrored. PLACEBO episodes: the same rule on the nearest multiple of 100
beyond F on that side that is not the wall ('round' rows), to answer 'a wall or just a round number'.
"""
import os
import numpy as np, pandas as pd
import flowlib as L

rows = []
bucket_rows = []
for day in L.DAYS:
    f = L.flow(day)
    p = L.panel(day)
    K = f["K"].astype(float); F = f["F"]; T = f["T"]
    px, dl, iv, gm = f["px"], f["delta"], f["iv"], f["gamma"]
    th = L.theta_b76(F[:, None], K[None], T[:, None], iv)            # rupees a year
    vg = L.vega_b76(F[:, None], K[None], T[:, None], iv)
    dF = np.diff(F, prepend=np.nan)
    res = np.full(px.shape, np.nan)
    for s in (0, 1):
        res[1:, :, s] = (px[1:, :, s] - px[:-1, :, s] - dl[:-1, :, s] * dF[1:, None]
                         - 0.5 * gm[:-1] * dF[1:, None] ** 2 - th[:-1] * L.MIN_YEAR)
    n = (K[None] - np.round(F / 50)[:, None] * 50) / 50
    use = (np.abs(n) <= 10)[:, :, None] & (px >= 1.0) & np.isfinite(res) & np.isfinite(vg)[:, :, None] & f["quoted"]
    use &= ~f["after_gap"][:, None, None]
    v3 = np.repeat(vg[:, :, None], 2, 2)
    num = np.where(use, res * v3, 0).sum(1); den = np.where(use, v3 * v3, 0).sum(1)
    a = np.where(den > 0, num / np.where(den > 0, den, 1), np.nan)   # [M, side] common vol shift (vol units a minute)
    e = np.where(use, res - a[:, None, :] * v3, np.nan)
    np.savez_compressed(os.path.join(L.OUT, f"resid_{day}.npz"), K=K, res=res, e=e, a=a, vega=vg, theta=th)
    m_ = pd.DataFrame({k: p["agg_" + k] for k in ("cwall_K", "pwall_K")})
    ok_min = ~f["after_gap"]
    e0 = np.nan_to_num(e)
    def tr(x, w=15):
        return L.trail(x, w)
    E15 = tr(e0); R15 = tr(np.nan_to_num(np.where(use, res, np.nan)))
    WR15, LO15, SC15, LL15, V15 = (tr(f[q + "_r"]) for q in ("WR", "LO", "SC", "LL", "V"))
    dOI15 = tr(f["dOI"])
    gap15 = tr((~ok_min).astype(float)) > 0
    out = L.fwd_outcomes(F)
    for side, sgn, wcol in ((0, 1, "cwall_K"), (1, -1, "pwall_K")):
        wall = m_[wcol].values
        stable = np.zeros(L.M, bool)
        for m in range(15, L.M):
            stable[m] = np.isfinite(wall[m]) and (wall[m - 15:m + 1] == wall[m]).all()
        rnd = np.where(sgn > 0, np.ceil(F / 100) * 100, np.floor(F / 100) * 100)
        rnd = np.where(rnd == wall, rnd + sgn * 100, rnd)
        for kind, tgt, okk in (("wall", wall, stable), ("round", rnd, np.ones(L.M, bool))):
            dist = sgn * (tgt - F)
            mv = np.full(L.M, np.nan); mv[15:] = sgn * (F[15:] - F[:-15])
            cond = okk & (dist > 0) & (dist <= 75) & (mv >= 10) & ~gap15
            cond[:20] = False; cond[346:] = False
            last = -99
            for m in np.where(cond)[0]:
                if cond[max(0, m - 30):m].any():
                    continue
                j = np.where(K == tgt[m])[0]
                if len(j) == 0:
                    rows.append(dict(day=day, minute=m, side=side, kind=kind, K=tgt[m], on_tape=False)); continue
                j = j[0]
                fut = F[m:m + 31]
                r = dict(day=day, minute=int(m), side=side, kind=kind, K=tgt[m], on_tape=True, dist=dist[m], mv15=mv[m],
                         expiry_day=bool(f["expiry_day"]), oi=f["oi"][m, j, side], px=px[m, j, side],
                         dtsq=np.log(f["tsq"][m, j, side] / f["tsq"][m - 15, j, side]),
                         dtbq=np.log(f["tbq"][m, j, side] / f["tbq"][m - 15, j, side]),
                         book_tilt=np.log(f["tsq"][m, j, side] / f["tbq"][m, j, side]),
                         spread_pct=f["spread"][m, j, side] / px[m, j, side],
                         E15=E15[m, j, side], E15_pct=E15[m, j, side] / px[m - 15, j, side], R15=R15[m, j, side],
                         a15=np.nansum(a[m - 14:m + 1, side]),
                         wr_share=WR15[m, j, side] / max(WR15[m, j, side] + LO15[m, j, side], 1.0),
                         open_net=dOI15[m, j, side] / max(f["oi"][m - 15, j, side], 1.0),
                         WR_cr=WR15[m, j, side] / L.CR, LO_cr=LO15[m, j, side] / L.CR, SC_cr=SC15[m, j, side] / L.CR, LL_cr=LL15[m, j, side] / L.CR,
                         adv15=sgn * out["move_15"][m], adv30=sgn * out["move_30"][m], adv60=sgn * out["move_60"][m],
                         breach30=bool(np.nanmax(sgn * (fut - tgt[m])) >= 0) if len(fut) == 31 else np.nan,
                         range30=out["range_30"][m], eff30=out["eff_30"][m])
                rows.append(r)
    # residual by bucket (strike-specific, rupees a minute as a share of price), for the 'by strike' table
    for s, sn in ((0, "c"), (1, "p")):
        nn = n if s == 0 else -n
        for b, (lo, hi) in dict(itm=(-99, -2), atm=(-1, 1), o13=(2, 4), o4p=(5, 99)).items():
            msk = (nn >= lo) & (nn <= hi) & np.isfinite(e[:, :, s])
            if msk.sum():
                bucket_rows.append(dict(day=day, expiry_day=bool(f["expiry_day"]), side=sn, bucket=b, n=int(msk.sum()),
                                        e_mean=float(e[:, :, s][msk].mean()), e_abs=float(np.abs(e[:, :, s][msk]).mean()),
                                        res_mean=float(res[:, :, s][msk].mean()), px=float(px[:, :, s][msk].mean())))
ap = pd.DataFrame(rows)
ap["disc"] = ap.day <= "2026-11-20"
ap.to_parquet(os.path.join(L.OUT, "approach.parquet"))
pd.DataFrame(bucket_rows).to_csv(os.path.join(L.OUT, "resid_bucket.csv"), index=False)
print(ap.groupby(["kind", "side", "on_tape"]).size())
