"""13 Dec, dealer angle, step 3: the gamma profile along the index axis and what the index then did.

    py -3.13 research/oiregime13dec/dealer/profile_test.py disc | all

At each minute total gamma is recomputed at hypothetical levels X = F-600 ... F+600 (10-point grid, each strike keeps
its own smile iv: sticky strike):  A(X) = sum_K (OI_call+OI_put)_K gamma_K(X),  B(X) = sum_K (OI_call-OI_put)_K gamma_K(X).
  X_peak = argmax A;  z_peak = (F - X_peak) / em_exp;  peak_ratio = A(F)/A(X_peak)
  X_flip = zero of B nearest F;  z_flip = (F - X_flip) / em_exp
  em_exp = F * atm_iv * sqrt(T): the one-sigma move left to expiry, points.
Outcome: ln(rv_h / (h * var_min)), h = 15, 30, 60. Baseline and bootstrap as conv_test.py. Price-only placebo:
z_round = distance of F to the nearest multiple of 100, over em_exp.
"""
import sys
import numpy as np
import pandas as pd
import lib as L
import conv_test as C

XS = dict(abs_z_peak=lambda s: np.abs(s.peak_dist / s.em_exp),
          peak_ratio=lambda s: s.peak_ratio,
          z_flip=lambda s: (s.flip_dist / s.em_exp).clip(-3, 3),
          abs_z_flip=lambda s: np.abs(s.flip_dist / s.em_exp).clip(0, 3),
          gshare_near=lambda s: s.gshare_near,
          PLACEBO_z_round=lambda s: np.abs(s.F - 100 * np.round(s.F / 100)) / s.em_exp)

if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "disc"
    s = pd.read_parquet(L.HERE + "/state.parquet")
    for k, f in XS.items():
        s[k] = f(s)
    s["hour"] = np.minimum(s.minute // 60, 5)
    gap = s.groupby("day").after_gap.transform(lambda a: a[::-1].rolling(61, min_periods=1).max()[::-1])
    s = s[(s.minute % 5 == 0) & (s.minute >= 5) & (gap == 0) & np.isfinite(s.atm_iv) & (s.gex_tot > 0)]
    for h in (15, 30, 60):
        s[f"y{h}"] = np.log(s[f"rv_{h}"] / (h * s.var_min))
    disc = s[s.day <= L.DISCOVERY_LAST]
    print("discovery description of the state variables (5-minute samples):")
    print(disc.assign(z_peak=disc.peak_dist / disc.em_exp)[["peak_dist", "z_peak", "peak_ratio", "flip_dist", "z_flip", "gshare_near", "em_exp"]]
          .describe(percentiles=[.1, .25, .5, .75, .9]).round(3).to_string())
    print("by sessions left: median |peak_dist| pts, median peak_ratio, share of minutes with a flip inside +-600")
    print(disc.groupby("sess_left").agg(pk=("peak_dist", lambda v: v.abs().median()), ratio=("peak_ratio", "median"),
                                        flip=("flip_dist", lambda v: v.notna().mean()), em=("em_exp", "median")).round(2).to_string())
    sd = {x: np.nanstd(C.resid(disc[np.isfinite(disc[x])], x)) for x in XS}
    mu = {x: disc[x].mean() for x in XS}
    for x in XS:
        s[x] = (s[x] - mu[x]) / sd[x]
    rows = []
    for nm, d in (("disc", s[s.day <= L.DISCOVERY_LAST]), ("held", s[s.day > L.DISCOVERY_LAST])):
        if nm == "held" and which != "all":
            continue
        for sub, dd in (("normal", d[~d.expiry_day]), ("expiry", d[d.expiry_day])):
            for x in XS:
                for h in (15, 30, 60):
                    y = f"y{h}"
                    q = dd[np.isfinite(dd[x]) & np.isfinite(dd[y])]
                    pt, lo, hi = L.boot_days(q, lambda t: C.coef(t, x, y), n=300)
                    rx, ry = C.resid(q, x), C.resid(q, y)
                    t = pd.DataFrame(dict(day=q.day.values, rx=rx, ry=ry))
                    sl = t.groupby("day").apply(lambda g: np.polyfit(g.rx, g.ry, 1)[0] if g.rx.std() > 0 else np.nan)
                    k, n, p = L.sign_test(sl.values)
                    rows.append(dict(set=f"{nm}/{sub}", x=x, h=h, n_days=q.day.nunique(), n_obs=len(q), coef_per_sd=pt, lo=lo, hi=hi,
                                     days_pos=k, days_n=n, sign_p=p))
    T = pd.DataFrame(rows)
    pd.set_option("display.width", 220)
    print(T.round(4).to_string(index=False))
    if which == "all":
        T.to_csv(L.HERE + "/profile_test.csv", index=False)
