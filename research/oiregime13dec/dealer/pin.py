"""13 Dec, dealer angle, step 4: pinning in the last two hours (13:30-15:30) of expiry days and the session before.

    py -3.13 research/oiregime13dec/dealer/pin.py disc | all

Per day, minutes 255..375, F = parity forward:
 (a) grid:  d50 = |F - nearest multiple of 50| (the strike grid), d25 = |F - nearest (50k+25)| (the placebo grid).
     A uniform F gives a mean of 12.5 for both.  pin_grid = mean(d25) - mean(d50)  (> 0: F sits nearer strikes).
 (b) big against small: K_lo < F <= K_hi bracket F. w = (OI_call+OI_put) x gamma at each (as of the minute).
     near_big = share of minutes F is nearer the bracket strike with the larger w (null 0.5).
     Round-number placebo: among minutes where the multiple of 100 in the bracket is the SMALLER w, the share of
     minutes F is nearer the round strike (if round numbers held the index without the money, this is > 0.5).
 (c) pull (discrete Ornstein-Uhlenbeck): F[m+5]-F[m] = kappa * (K* - F[m]) + e, K* = the strike with the largest w
     within 75 points of F at minute m; placebo K*+25; and on the nearest multiple of 100 when that is not K*.
     kappa per 5 minutes; > 0 is a pull toward the strike. Also split by time left and by the strike's gamma share.
"""
import sys
import numpy as np
import pandas as pd
import lib as L

W0, W1 = 255, 375


def day_rows(day):
    p = L.panel(day)
    K = p["K"].astype(float)
    F, T = p["agg_F"], p["agg_T_years"]
    rows = []
    for m in range(W0, W1 + 1):
        if not np.isfinite(F[m]):
            continue
        s = p["iv"][m]
        _, g, _, _ = L.greeks(F[m], K, T[m], s)
        w = np.nan_to_num(np.nan_to_num(p["oi"][m]).sum(1) * g)
        oi = np.nan_to_num(p["oi"][m]).sum(1)
        jhi = int(np.searchsorted(K, F[m]))
        if jhi <= 0 or jhi >= len(K):
            continue
        jlo = jhi - 1
        big = jhi if w[jhi] >= w[jlo] else jlo
        small = jlo if big == jhi else jhi
        near = jhi if (K[jhi] - F[m]) <= (F[m] - K[jlo]) else jlo
        win = np.abs(K - F[m]) <= 75
        jstar = int(np.where(win, w, -1).argmax())
        rnd = 100 * np.round(F[m] / 100)
        rows.append(dict(day=day, minute=m, F=F[m], d50=abs(F[m] - 50 * np.round(F[m] / 50)),
                         d25=abs(F[m] - 25 - 50 * np.round((F[m] - 25) / 50)),
                         near_big=float(near == big), big_is_round=float(K[big] % 100 == 0), near_is_round=float(K[near] % 100 == 0),
                         w_ratio=w[big] / max(w[small], 1e-9), kstar=K[jstar], wstar_share=w[jstar] / max(w.sum(), 1e-9),
                         oistar=oi[jstar], gstar_lots=w[jstar] / L.LOT, rnd=rnd, rnd_is_star=float(rnd == K[jstar]),
                         fwd5=F[m + 5] - F[m] if m + 5 <= W1 and np.isfinite(F[m + 5]) else np.nan,
                         gap=bool(p["agg_after_gap"][m]), mleft=W1 - m))
    return pd.DataFrame(rows)


def kappa(d, target):
    d = d[np.isfinite(d.fwd5) & ~d.gap]
    x = (d[target] - d.F).values
    y = d.fwd5.values
    return (x * y).sum() / (x * x).sum() if len(d) > 10 else np.nan


def summarize(R, tag):
    out = []
    for day, d in R.groupby("day"):
        d = d.copy()
        d["kstar25"] = d.kstar + 25
        nr = d[d.rnd_is_star == 0]
        rs = d[(d.big_is_round == 0)]                         # the round strike of the bracket is the smaller one
        out.append(dict(day=day, n=len(d), pin_grid=d.d25.mean() - d.d50.mean(), d50_close=d.d50.iloc[-1],
                        near_big=d.near_big.mean(), near_round_when_small=rs.near_is_round.mean() if len(rs) > 20 else np.nan,
                        n_round_small=len(rs), kappa_star=kappa(d, "kstar"), kappa_plc25=kappa(d, "kstar25"),
                        kappa_round_notstar=kappa(nr, "rnd"), kappa_last30=kappa(d[d.mleft <= 35], "kstar"),
                        wstar_share=d.wstar_share.median(), gstar_lots=d.gstar_lots.median(),
                        absdist_star=(d.F - d.kstar).abs().mean()))
    t = pd.DataFrame(out)
    print(f"\n== {tag}: {len(t)} days ==")
    print(t.round(3).to_string(index=False))
    for c, null in (("pin_grid", 0), ("near_big", 0.5), ("near_round_when_small", 0.5), ("kappa_star", 0), ("kappa_plc25", 0),
                    ("kappa_round_notstar", 0), ("kappa_last30", 0)):
        k, n, pv = L.sign_test(t[c].values - null)
        print(f"  {c:24s} mean {t[c].mean():8.3f}  median {t[c].median():8.3f}  days above null {k}/{n}  sign p {pv:.3f}")
    return t.assign(set=tag)


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "disc"
    st = pd.read_parquet(L.HERE + "/state.parquet", columns=["day", "sess_left"]).drop_duplicates("day").set_index("day").sess_left
    R = pd.concat([day_rows(d) for d in L.days()], ignore_index=True)
    R["sess_left"] = R.day.map(st)
    R["disc"] = R.day <= L.DISCOVERY_LAST
    R.to_parquet(L.HERE + "/pin_minutes.parquet")
    allT = []
    for nm, flag in (("disc", True), ("held", False)):
        if nm == "held" and which != "all":
            continue
        for sub, sel in (("expiry day", R.sess_left == 0), ("day before", R.sess_left == 1), ("other days", R.sess_left >= 2)):
            allT.append(summarize(R[(R.disc == flag) & sel], f"{nm} / {sub}"))
        # pooled pull by gamma share and time left, expiry + day before, day-clustered bootstrap
        d = R[(R.disc == flag) & (R.sess_left <= 1)].copy()
        cut = R[R.disc & (R.sess_left <= 1)].wstar_share.median()
        print(f"\n{nm}: pooled kappa (per 5 min) toward K*, expiry day + day before, bootstrap over days; share cut {cut:.3f} from discovery")
        for lab, q in (("all", d), ("K* gamma share above the discovery median", d[d.wstar_share > cut]),
                       ("K* gamma share below", d[d.wstar_share <= cut]), ("last 35 min", d[d.mleft <= 35]),
                       ("13:30-14:55", d[d.mleft > 35])):
            pt, lo, hi = L.boot_days(q, lambda t: kappa(t, "kstar"), n=1000)
            q2 = q.assign(k25=q.kstar + 25)
            p2, l2, h2 = L.boot_days(q2, lambda t: kappa(t, "k25"), n=1000)
            print(f"  {lab:44s} days {q.day.nunique():2d} n {len(q):5d}  kappa {pt:7.4f} [{lo:7.4f}, {hi:7.4f}]   placebo+25 {p2:7.4f} [{l2:7.4f}, {h2:7.4f}]")
    if which == "all":
        pd.concat(allT).to_csv(L.HERE + "/pin_days.csv", index=False)
