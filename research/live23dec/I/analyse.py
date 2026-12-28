"""Judges the walked forecasts by DAY. For each horizon: the share right on every day against three plain rules, the clear
leans the page states, and what the stated chance of 'up' was worth."""
import glob, os, sys, numpy as np
H = (60, 120, 180, 300, 600, 900, 1800); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'origins')
PS = np.array([.1, .25, .5, .75, .9]); Z = np.array([-1.2816, -.6745, 0, .6745, 1.2816])
D = {}
for f in sorted(glob.glob(os.path.join(OUT, '2026-*.npz'))):
    z = np.load(f); R, S = z['R'], z['S']; D[os.path.basename(f)[:10]] = (R, S)
days = list(D); print(len(days), 'days', days[0], days[-1])
from math import comb
sgn = lambda k, n: sum(comb(n, i) for i in range(max(k, n - k), n + 1)) / 2 ** n * 2 if n else 1
def back(S, t, sec):
    k = np.searchsorted(S[:, 0], t - sec + .5) - 1; ok = (k >= 0); v = np.where(ok, S[np.maximum(k, 0), 1], np.nan)
    return np.where(ok & (np.abs(S[np.maximum(k, 0), 0] - (t - sec)) <= 2), v, np.nan)
tab = {}
for j, h in enumerate(H):
    rows = []; band = []; prior = []
    for d in days:
        R, S = D[d]; t, F = R[:, 0], R[:, 1]; mu, sd = R[:, 2 + j], R[:, 9 + j]; lo, hi = R[:, 16 + j], R[:, 23 + j]          # in units of sd
        Fh = back(S, t + h, 0); y = Fh - F; prev = F - back(S, t, h); close = t + h <= t[0] // 86400 * 86400 + 36000 + .5
        ok = np.isfinite(y) & (y != 0) & np.isfinite(prev) & close & (mu != 0)
        z = mu / sd; y_, m_, p_ = y[ok], mu[ok], prev[ok]; zz = z[ok]
        # stated chance of up, as the page computes it
        c = (hi - lo) / 2 / 1.2816
        q = mu[:, None] + c[:, None] * Z[None, :] * sd[:, None]
        up = np.array([.9 if 0 < a[0] else .1 if 0 > a[4] else 1 - np.interp(0, a, PS) for a in q])[ok]
        base = np.mean(prior) if prior else .5; prior.append((y_ > 0).mean())
        lean = np.abs(zz) >= .15; clear = np.abs(zz) >= .35; stated = lean & (np.abs(y_) >= .25 * sd[ok])
        late = (np.sign(m_) * (Fh - back(S, t + 5, 0))[ok]); sr = np.sign(m_) == np.sign(y_); pr = (np.sign(p_) == np.sign(y_)) | ((p_ == 0) & (np.arange(len(p_)) % 2 == 0))
        rows.append(dict(d=d, n=ok.sum(), hit=sr.mean(), up=(y_ > 0).mean(), cont=pr.mean(), nl=lean.sum(), hl=sr[lean].mean() if lean.sum() else np.nan,
             cl=pr[lean].mean() if lean.sum() else np.nan, ul=(y_ > 0)[lean].mean() if lean.sum() else np.nan, pts=(np.sign(m_) * y_)[lean].mean() if lean.sum() else np.nan, late=np.nanmean(late[lean]) if lean.sum() else np.nan, nc=clear.sum(), hc=sr[clear].mean() if clear.sum() else np.nan,
             hs=sr[stated].mean() if stated.sum() else np.nan, brier=((up - (y_ > 0)) ** 2).mean(), bb=((base - (y_ > 0)) ** 2).mean(), cov=((y >= mu + lo * sd) & (y <= mu + hi * sd))[np.isfinite(y) & close].mean(), base=max(base, 1 - base)))
        band += [(d, u, float(v > 0)) for u, v in zip(up, y_)]
    tab[h] = rows
    G = lambda k, r: np.array([x[k] for x in r], float)
    for nm, r in (('ALL', rows), ('Nov', [x for x in rows if x['d'] < '2026-12']), ('Dec', [x for x in rows if x['d'] >= '2026-12'])):
        if not r: continue
        n = len(r); a, u, c = G('hit', r), G('up', r), G('cont', r); best = np.maximum(np.maximum(c, 1 - c).mean() * 0 + np.maximum(c.mean(), 1 - c.mean()), u.mean())
        L = [x for x in r if x['nl'] >= max(12, h / 5)]; hl, cl, ul, nl = G('hl', L), G('cl', L), G('ul', L), G('nl', L)
        w = int((a <= .5).sum()); wl = int((hl <= .5).sum())
        print(f"{h//60:>2} min {nm}: days {n}; every forecast: days at or under half {w}, right {a.mean():.3f} (up {u.mean():.3f}, last move continues {c.mean():.3f}), days not above max(continues,reverses) {int((a <= np.maximum(c, 1-c)).sum())}; "
              f"Brier {G('brier',r).mean():.4f} v half .2500, days worse than half {int((G('brier',r) >= .25).sum())}; range caught {G('cov',r).mean():.3f} | LEANS: days with leans {len(L)}, at or under half {wl}, right by day {np.nanmean(hl) if L else 0:.3f}, last-move rule on the same {np.nanmean(cl) if L else 0:.3f}, up {np.nanmean(ul) if L else 0:.3f}, gain {np.nanmean(G('pts',L)) if L else 0:+.2f} pts ({np.nanmean(G('late',L)) if L else 0:+.2f} if entered 5 s later), median n {np.median(nl) if L else 0:.0f}; clear: {np.nanmean(G('hc',L)) if L else 0:.3f} on {int((G('nc',L)>0).sum())} days; as the Lab counts {np.nanmean(G('hs',L)) if L else 0:.3f}")
    B = np.array([(x[1], x[2]) for x in band]); dd = np.array([x[0] for x in band]); e = [0, .3, .4, .45, .5, .55, .6, .7, 1.01]
    print('     stated chance of up -> happened:', '; '.join(f"{100*a:.0f}-{100*min(b,1):.0f}%: said {100*B[m,0].mean():.0f} was {100*B[m,1].mean():.0f} (n {m.sum()}, {len(set(dd[m]))} d)" for a, b in zip(e, e[1:]) for m in [(B[:, 0] >= a) & (B[:, 0] < b)] if m.sum() > 50))
if len(sys.argv) > 1:
    for x in tab[int(sys.argv[1])]: print({k: (round(float(v), 3) if k != 'd' else v) for k, v in x.items()})
