# Part E: the comparison of 7.D on recorded purchases: upside first against downside first, with and without the levels
from lib23 import *
import datetime as dt, warnings
warnings.filterwarnings("ignore")
from scipy import stats
from collections import Counter
from sklearn.linear_model import LogisticRegression
R = [r for a in ("00", "12", "30") for r in read(W / f"x_buy_{a}.csv")]
F = lambda c, d=np.nan: np.array([num(r[c], d) for r in R])
day = np.array([r["session"] for r in R]); print(len(R), "purchases on", len(set(day)), "days")
mid, step, spread = F("mid"), F("step"), F("spread"); step = np.maximum(step, .005)
sup, res = F("support"), F("resistance")
kindof = lambda n: "swing" if "swing" in n else "opening" if n.startswith("OR") else "prior" if "prior" in n else "day" if n else ""
ks = np.array([kindof(r["sup"]) for r in R]); kr = np.array([kindof(r["res"]) for r in R])
dte = np.array([(dt.date.fromisoformat(r["expiry"]) - dt.date.fromisoformat(r["session"])).days for r in R]).astype(float)
base = np.c_[spread, np.log(mid), np.clip(F("move"), -8, 8), np.abs(np.clip(F("move"), -8, 8)), F("rng"), np.log(step), dte == 0, np.log1p(dte), np.array([r["rr"] == "PE" for r in R]), (F("sec") - 900) / 60].astype(float)
ru, rd = np.clip((res / mid - 1) * 100, 0, 20), np.clip((1 - sup / mid) * 100, 0, 20); mu, md = np.isnan(res), np.isnan(sup)
ru0, rd0 = np.where(mu, 0, ru), np.where(md, 0, rd)
lv = np.c_[ru0, rd0, np.where(mu, 0, np.log1p(ru0 / step)), np.where(md, 0, np.log1p(rd0 / step)), mu, md,
           ks == "swing", ks == "prior", ks == "opening", kr == "swing", kr == "prior", kr == "opening", F("nsup", 0), F("nres", 0)].astype(float)
def fit(X, y, Z):
    m, s = X.mean(0), X.std(0); s[s < 1e-8] = 1; N = lambda A: np.clip((A - m) / s, -5, 5)
    k = LogisticRegression(C=.1, max_iter=2000, tol=1e-8).fit(N(X), y); P = k.predict_proba(N(Z)); c = list(k.classes_)
    return P[:, c.index("up")] - P[:, c.index("down")]
for name, txt in (("m10", "10 % within 30 minutes"), ("m5", "5 % within 10 minutes")):
    o = np.array([r[name] for r in R]); print("\n==", txt, dict(Counter(o)))
    m = np.isin(o, ["up", "down", "neither"]); tr, te = m & (day < "2026-12-01"), m & (day >= "2026-12-01")
    v = np.where(o == "up", 1., np.where(o == "down", -1., 0.)); X1 = np.c_[base, lv]
    b0, b1 = fit(base[tr], o[tr], base[te]), fit(X1[tr], o[tr], X1[te]); bc = np.repeat(v[tr].mean(), te.sum()); vt, dd = v[te], day[te]
    e = lambda b: (vt - b) ** 2 / 4
    print("taught on %d of %d days, judged on %d of %d days; came: up %.1f, down %.1f, neither %.1f of 100" % (tr.sum(), len(set(day[tr])), te.sum(), len(set(dd)), *(np.mean(o[te] == q) * 100 for q in ("up", "down", "neither"))))
    print("error: always the average %.5f | without levels %.5f | with levels %.5f" % (e(bc).mean(), e(b0).mean(), e(b1).mean()))
    for nm, gain in (("average -> without levels", e(bc) - e(b0)), ("without -> with levels", e(b0) - e(b1))):
        d = np.array([gain[dd == D].mean() for D in np.unique(dd)]); a, lo, hi = day_range(d); sd = d.std(ddof=1); n = te.sum() / len(d)
        print("  %-28s gain %+.5f (%+.5f to %+.5f), better on %d of %d days, day-to-day spread %.5f = %.1f x unrelated cases, %.0f cases a day; days for 8 in 10: %s as measured, %s at the upper end" % (nm, a, lo, hi, (d > 0).sum(), len(d), sd, sd / (gain.std(ddof=1) / math.sqrt(n)), n, need(a, sd), need(hi, sd)))
        print("     a true gain of 0.00169 would need %s days here; smallest gain these %d days could have shown 8 times in 10: %.5f" % (need(.00169, sd), len(d), smallest(sd, len(d))))
    pts = 15 * np.clip((b1 - b0) / 2, -1, 1); a = np.abs(pts)
    print("  the 15-point row: middle size %.2f, ninth tenth %.2f, largest %.2f, 1 or more %.0f %%" % (np.median(a), np.percentile(a, 90), a.max(), (a >= 1).mean() * 100))
    hi, lo = pts >= np.quantile(pts, .75), pts <= np.quantile(pts, .25)
    def tail(mask): return "%d cases, balance %+.1f of 100" % (mask.sum(), vt[mask].mean() * 100)
    g = np.random.default_rng(23); U = np.unique(dd); S = np.array([[vt[hi & (dd == D)].sum(), (hi & (dd == D)).sum(), vt[lo & (dd == D)].sum(), (lo & (dd == D)).sum()] for D in U]); q = S[g.integers(0, len(U), (10000, len(U)))].sum(1); df = (q[:, 0] / q[:, 1] - q[:, 2] / q[:, 3]) * 100
    print("  best quarter of the row:", tail(hi), "| worst quarter:", tail(lo), "| difference %+.1f (%+.1f to %+.1f)" % ((vt[hi].mean() - vt[lo].mean()) * 100, *np.percentile(df, [2.5, 97.5])))
    np.savez(W / f"e_{name}.npz", b0=b0, b1=b1, v=vt, day=dd)
