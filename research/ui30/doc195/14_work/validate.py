"""Test of the method itself.
1  walk() against the exact answer for a coin-toss walk on a grid.
2  a made-up price without direction, from the real purchases, through the WHOLE procedure (contact, zone, outcome): the measured difference must be 0.
   This also gives the chance of arrival without direction."""
import sys, time
from lib import *
import events as E
rng = np.random.default_rng(5); t0 = time.time()
def fly(x, pool, lim, T, K):
    """share held / broke; x and lim per case, pool[case, steps] in widths"""
    n = len(x); h = np.zeros(n); k = np.zeros(n); ci = np.repeat(np.arange(n), K); y = x[ci].astype(float); L = pool.shape[1]
    for t in range(T + 1):
        if t: y += pool[ci, rng.integers(0, L, len(ci))] * rng.choice([-1, 1], len(ci))
        u = y >= lim[ci]; d = y <= -lim[ci]; h += np.bincount(ci[u], minlength=n); k += np.bincount(ci[d], minlength=n); s = ~(u | d); ci, y = ci[s], y[s]
        if not len(ci): break
    return h / K, k / K
# 1: steps of exactly 0.25 widths, barriers at +-2 exactly reachable: chance = (x+2)/4
x = np.array([-1., 0, .25, .5, 1.]); h, k = fly(x, np.full((5, 1), .25), np.full(5, 2 - 1e-9), 5000, 20000)
print('grid walk, exact', ((x + 2) / 4).round(4), 'found', h.round(4))
m, B, A, U = E.read_ep(); v = pd.read_csv(H + 'visits_1.csv'); PRE = E.PRE
ix = np.maximum.accumulate(np.where(U, np.arange(U.shape[1]), -1), axis=1); ix = np.maximum(ix, 0); M = (B + A) / 2; M = M[np.arange(len(M))[:, None], ix]
P = np.diff(M[:, PRE - 60:PRE], axis=1)[v.ep.values] / v.w.values[:, None]            # 59 one-second steps before the purchase
u = (v.sp0 / v.w).values; lim = 2 + u / 2 - 1e-9; n = len(v); W = 12; res = []
print('prepared', f'{time.time()-t0:.0f}s', flush=True)
for world in range(W):
    y = v.x0.values.copy(); y0 = y.copy(); con = np.full(n, -1); xc = np.full(n, np.nan); act = np.ones(n, bool)
    for t in range(1, 91):
        i = np.flatnonzero(act); y[i] += P[i, rng.integers(0, P.shape[1], len(i))] * rng.choice([-1, 1], len(i)); hit = i[y[i] <= 1 + 1e-9]; con[hit] = t; xc[hit] = y[hit]; act[hit] = False
    c = np.flatnonzero(con > 0); one_h, one_b = fly(xc[c], P[c], lim[c], 90, 1); nh, nb = fly(xc[c], P[c], lim[c], 90, 40)
    g = (one_h + one_b) > 0; e = np.divide(nh, nh + nb, out=np.full(len(c), .5), where=(nh + nb) > 0)
    res.append((len(c) / n, one_h[g].mean(), e[g].mean(), xc[c][g].mean(), g.mean()))
r = np.array(res); d = 100 * (r[:, 1] - r[:, 2])
print('worlds', W, 'arrival %', (100 * r[:, 0]).mean().round(2), '| held %', (100 * r[:, 1]).mean().round(2), 'expected %', (100 * r[:, 2]).mean().round(2), '| difference', d.mean().round(3), '+-', (d.std(ddof=1) / W ** .5).round(3), '| mean x at contact', r[:, 3].mean().round(3), f'{time.time()-t0:.0f}s')
print('real: arrival %', round(100 * (v.state == 'contact').mean(), 2), 'mean x', round(v.xc.mean(), 3))
