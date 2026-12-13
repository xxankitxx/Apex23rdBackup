"""13 Dec, dealer angle, step 1: the per-minute exposure maps and the standard outcomes -> state.parquet, prof.npz.

    py -3.13 research/oiregime13dec/dealer/build_state.py

Everything at minute m uses only what the panel holds at minute m (the panel is causal). Outcome columns (move_*,
rv_*, range_30, eff_30, ac_30) look FORWARD and are never used in a label. Formulas: lib.py and findings.md.
"""
import os
import numpy as np
import pandas as pd
import lib as L

GRID = np.arange(-600, 601, 10.0)          # hypothetical index levels round F, points


def book_step(pos, oi_prev, oi_now, imb):
    """convention C1: the hedgers' inferred position. Fresh net OI (rise) is given to the aggressor in the direction
    of the signed-volume imbalance, the hedger takes the other side; a fall in OI shrinks the book pro rata."""
    ok = np.isfinite(oi_prev) & np.isfinite(oi_now)
    d = np.where(ok, oi_now - oi_prev, 0.0)
    up = d > 0
    pos = np.where(up, pos - d * imb, pos)
    dn = (d < 0) & (oi_prev > 0)
    pos = np.where(dn, pos * np.where(oi_prev > 0, oi_now / np.where(oi_prev > 0, oi_prev, 1), 1), pos)
    return pos


def one(day, carry):
    p = L.panel(day)
    K = p["K"].astype(float)
    F, T = p["agg_F"], p["agg_T_years"]
    oi = p["oi"]
    iv = p["iv"]
    exp = str(p["expiry"])
    M = len(F)
    sl = L.sessions_left_after(day, exp)
    after_gap = p["agg_after_gap"]
    buy, sell = np.nan_to_num(p["buy"]), np.nan_to_num(p["sell"])
    # C1 state carried through the expiry cycle
    keyK = {int(k): j for j, k in enumerate(K)}
    pos = np.zeros((len(K), 2))
    last_oi = np.full((len(K), 2), np.nan)
    if carry.get("exp") == exp:
        for k, (ps, lo) in carry["book"].items():
            if k in keyK:
                pos[keyK[k]] = ps
                last_oi[keyK[k]] = lo
    netagg = np.zeros(len(K))                                # C2: units the aggressors have net bought today, per strike
    rows = []
    prof = np.full((M, 2, len(GRID)), np.nan)
    for m in range(M):
        r = dict(day=day, minute=m)
        if not np.isfinite(F[m]):
            rows.append(r)
            continue
        s = iv[m]
        o = np.nan_to_num(oi[m])
        dc, g, ch, va = L.greeks(F[m], K, T[m], s)
        ok = np.isfinite(g)
        g0, ch0, va0, dc0 = (np.where(ok, x, 0.0) for x in (g, ch, va, dc))
        oc, op = o[:, 0], o[:, 1]
        ot = oc + op
        # ATM iv by interpolation at F
        fin = np.isfinite(s)
        atm = np.interp(F[m], K[fin], s[fin]) if fin.sum() >= 2 else np.nan
        Tm = max(T[m], L.T_FLOOR)
        em_exp = F[m] * atm * np.sqrt(Tm)                    # one-sigma move left to expiry, points
        mins_left = (M - 1 - m) + 375 * sl                   # trading minutes left to expiry
        var_min = (F[m] * atm) ** 2 * Tm / max(mins_left, 1)  # implied variance per TRADING minute (overnight weight 0)
        r.update(F=F[m], T=T[m], atm_iv=atm, em_exp=em_exp, var_min=var_min, mins_left=mins_left,
                 dex_c=(oc * dc0).sum(), dex_p=(op * (dc0 - 1) * ok).sum(),
                 gex_tot=(ot * g0).sum(), gex_cp=((oc - op) * g0).sum(),
                 gex_c=(oc * g0).sum(), gex_p=(op * g0).sum(),
                 charm_tot=(ot * ch0).sum() / 8760.0, charm_cp=((oc - op) * ch0).sum() / 8760.0,     # delta units / hour
                 vanna_tot=(ot * va0).sum() * 0.01, vanna_cp=((oc - op) * va0).sum() * 0.01)      # delta units / vol point
        # C1 book
        if m >= 1:
            b2 = buy[m] + buy[m - 1]
            s2 = sell[m] + sell[m - 1]
            imb = np.where(b2 + s2 > 0, (b2 - s2) / np.where(b2 + s2 > 0, b2 + s2, 1), 0.0)
            if after_gap[m]:
                imb = imb * 0.0
        else:
            imb = np.zeros((len(K), 2))
        pos = book_step(pos, last_oi, oi[m], imb)
        last_oi = np.where(np.isfinite(oi[m]), oi[m], last_oi)
        r["gex_C1"] = (pos.sum(1) * g0).sum()                # hedgers' inferred gamma, units/pt (signed)
        r["cov_C1"] = np.abs(pos).sum() / max(ot.sum(), 1)
        if not after_gap[m]:
            netagg += (buy[m] - sell[m]).sum(1)
        r["gex_C2"] = -(netagg * g0).sum()                   # hedgers short what the aggressors net bought today, at today's gamma
        r["sgnvol_share"] = np.abs(netagg).sum() / max(ot.sum(), 1)
        # the gamma profile along the index axis (sticky strike)
        X = F[m] + GRID
        G = L.gamma_at(X[:, None], K[None, :], T[m], np.where(ok, s, np.nan)[None, :])
        G = np.nan_to_num(G)
        A = (G * ot[None]).sum(1)
        B = (G * (oc - op)[None]).sum(1)
        prof[m, 0], prof[m, 1] = A, B
        jp = int(A.argmax())
        r.update(peak_dist=-GRID[jp], peak_ratio=A[len(GRID) // 2] / A[jp] if A[jp] > 0 else np.nan)   # F - X_peak
        sg = np.sign(B)
        cr = np.where(sg[:-1] * sg[1:] < 0)[0]
        if len(cr):
            xz = GRID[cr] - B[cr] * (GRID[cr + 1] - GRID[cr]) / (B[cr + 1] - B[cr])
            j = np.abs(xz).argmin()
            r["flip_dist"] = -xz[j]                          # F - X_flip (nearest zero of call-minus-put gamma)
        else:
            r["flip_dist"] = np.nan
        # the single strongest strike and the nearest strike
        w = ot * g0
        jn = int(np.abs(K - F[m]).argmin())
        jb = int(w.argmax())
        js = int(np.where(np.abs(K - F[m]) <= 75, w, -1).argmax())      # K*: the largest OI x gamma within 75 points
        r.update(k_near=K[jn], gshare_near=w[jn] / w.sum() if w.sum() > 0 else np.nan, k_gmax=K[jb],
                 oi_near=ot[jn], oi_tot=ot.sum(), kstar=K[js], wstar_share=w[js] / w.sum() if w.sum() > 0 else np.nan)
        rows.append(r)
    carry.clear()
    carry.update(exp=exp, book={int(K[j]): (pos[j].copy(), last_oi[j].copy()) for j in range(len(K))})
    d = pd.DataFrame(rows)
    for c in ("after_gap", "blackout", "fut", "spot", "vix", "fut_vol", "fut_buy", "fut_sell", "fut_midv", "fut_oi", "basis"):
        d[c] = p["agg_" + c]
    d["expiry_day"] = bool(p["expiry_day"])
    d["sess_left"] = sl
    # ── outcomes (forward looking; never in a label) ──
    f = d.F.values
    df1 = np.diff(f, append=np.nan)                          # F[m+1]-F[m]
    for h in (5, 15, 30, 60):
        mv = np.full(M, np.nan)
        mv[:M - h] = f[h:] - f[:M - h]
        d[f"move_{h}"] = mv
    sq = np.nan_to_num(df1 ** 2)
    ab = np.nan_to_num(np.abs(df1))
    okd = np.isfinite(df1).astype(float)
    cs, ca, cn = (np.concatenate([[0], np.cumsum(x)]) for x in (sq, ab, okd))
    pr = np.nan_to_num(df1[:-1] * df1[1:])
    cp = np.concatenate([[0], np.cumsum(pr)])
    for h in (15, 30, 60):
        rv = np.full(M, np.nan)
        full = cn[h:] - cn[:len(cn) - h]
        rv[:M - h] = np.where(full[:M - h] == h, (cs[h:] - cs[:len(cs) - h])[:M - h], np.nan)
        d[f"rv_{h}"] = rv
    h = 30
    path = np.full(M, np.nan)
    path[:M - h] = (ca[h:] - ca[:len(ca) - h])[:M - h]
    d["eff_30"] = np.abs(d.move_30) / np.where(path > 0, path, np.nan)
    rng = np.full(M, np.nan)
    for m in range(M - h):
        w = f[m:m + h + 1]
        if np.isfinite(w).all():
            rng[m] = w.max() - w.min()
    d["range_30"] = rng
    ac = np.full(M, np.nan)                                  # sum r_t r_{t+1} / sum r_t^2 over the next 30 one-minute moves
    num = (cp[h - 1:] - cp[:len(cp) - h + 1])
    ac[:M - h] = num[:M - h] / np.where(d.rv_30.values[:M - h] > 0, d.rv_30.values[:M - h], np.nan)
    d["ac_30"] = ac
    d["cross_30"] = np.nan
    d.loc[:M - h - 1, "cross_30"] = num[:M - h]              # numerator kept so days can be pooled properly
    return d, prof


if __name__ == "__main__":
    carry, A, P = {}, [], {}
    for day in L.days():
        d, prof = one(day, carry)
        A.append(d)
        P[day] = prof.astype(np.float32)
        x = d.iloc[200]
        print(day, f"F {x.F:.0f} iv {x.atm_iv:.3f} gex {x.gex_tot / L.LOT:,.0f} lots/pt  1% = {x.gex_tot * x.F ** 2 / 100 / 1e7:,.0f} cr"
              f"  charm {x.charm_tot / L.LOT:,.0f} lots/h  C1 cov {x.cov_C1:.2f}", flush=True)
    s = pd.concat(A, ignore_index=True)
    s.to_parquet(os.path.join(L.HERE, "state.parquet"))
    np.savez_compressed(os.path.join(L.HERE, "prof.npz"), grid=GRID, **P)
