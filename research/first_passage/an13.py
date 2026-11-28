"""29 Nov review fixes: two measurements the corrected card needs.
(a) the engine measures Nifty's speed on the SPOT index; the year history is FUTURES. Ratio of the two variances.
(b) how fast real premiums decay inside the session, against the engine's theta_min (which spreads a whole calendar
    day's decay over the 375 trading minutes)."""
import math, sys, numpy as np
import fplab as L
FL = L.FL
import lab1s
ra, rb = [], []
for d in FL.days():
    D = FL.load_day(d)
    if D is None: continue
    sp = D["sis"][:, 2].astype(float)
    if np.isfinite(sp).mean() < 0.8: continue
    sp = FL._ffill0(sp); pf = FL._ffill0(np.asarray(D["fwd"], float))
    try: H = lab1s.session(d)
    except Exception: H = None
    fu = FL._ffill0(np.asarray(H["fwd"], float)) if H is not None else None
    for i in range(2700, 20700, 300):
        a = L.var_min(sp, i)
        if not a: continue
        if fu is not None:
            b = L.var_min(fu, i)
            if b: ra.append((d, b / a))
        c = L.var_min(pf, i)
        if c: rb.append((d, c / a))
def summ(name, r):
    x = np.array([v for _, v in r]); days = sorted({d for d, _ in r})
    per = [np.median([v for dd, v in r if dd == d]) for d in days]
    print("%s: n %d over %d days  median %.2f  mean %.2f  by-day median range %.2f-%.2f  ratio of means %.2f" % (name, len(x), len(days), np.median(x), x.mean(), min(per), max(per), 0))
if ra: summ("(a) futures variance / spot variance", ra)
summ("    parity-forward variance / spot variance", rb)
print()
num = {0: 0.0, 1: 0.0}; den = {0: 0.0, 1: 0.0}; cnt = {0: 0, 1: 0}; perday = []
for d in FL.days():
    D = FL.load_day(d)
    if D is None: continue
    fw = FL._ffill0(np.asarray(D["fwd"], float)); e = int(bool(D["dte0"])); dn = dd = 0.0
    for i in range(1800, 19800 - 1800 + 1, 900):
        j = i + 1800
        if not (np.isfinite(fw[i]) and np.isfinite(fw[j])) or D["black"][i] or D["black"][j]: continue
        for k, K in enumerate(D["K"]):
            if abs(K - fw[i]) > 110: continue
            for c, call in ((0, True), (1, False)):
                q0, q1 = D["opt"][i, k, c].astype(float), D["opt"][j, k, c].astype(float)
                if not (np.isfinite(q0[:2]).all() and np.isfinite(q1[:2]).all()): continue
                m0, m1 = 0.5 * (q0[0] + q0[1]), 0.5 * (q1[0] + q1[1])
                if m0 < 20: continue
                iv = float(FL.iv_of(fw[i], float(K), D["T"][i], m0, call))
                if not np.isfinite(iv): continue
                dl, gm, th = (float(x) for x in FL.greeks(fw[i], float(K), D["T"][i], iv, call))
                dF = fw[j] - fw[i]
                res = (m1 - m0) - (dl * dF + 0.5 * gm * dF * dF)
                num[e] += res; den[e] += th * 30.0; cnt[e] += 1; dn += res; dd += th * 30.0
    if dd: perday.append((d, e, dn / dd))
for e in (0, 1):
    if cnt[e]: print("(b) %s days: realised 30-min decay / (theta_min x 30) = %.2f   (%d option-windows)" % ("expiry" if e else "other", num[e] / den[e], cnt[e]))
x = [r for _, e, r in perday if not e]; print("    other days, per day: median %.2f, quartiles %.2f-%.2f, n %d ; calendar-rate would be %.2f" % (np.median(x), np.percentile(x, 25), np.percentile(x, 75), len(x), 375 / 1440))
x = [r for _, e, r in perday if e]; print("    expiry days, per day:", [round(v, 2) for v in x])
