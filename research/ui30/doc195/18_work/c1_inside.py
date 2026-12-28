"""Additions, October and November only (22 teaching days), one day left out at a time. December is not opened here."""
from lib18 import *
t = load(); d = t['K_day']; tr = d < SPLIT; X = t['K_X'][tr][:, :6]; y = t['K_y'][tr]; d = d[tr]; A = np.load(H + 'add.npz')['A'][tr]
def lodo(M):
    p = np.zeros(len(y))
    for u in np.unique(d):
        a = d != u; F, G = M[a].copy(), M[~a].copy(); mu = np.nanmean(F, 0); F = np.where(np.isnan(F), mu, F); G = np.where(np.isnan(G), mu, G)
        p[~a], _ = fit(F, y[a], G)
    return p
base = lodo(X); LB = (base - y) ** 2; const = np.zeros(len(y))
for u in np.unique(d): const[d == u] = y[d != u].mean()
print('teaching visits', len(y), 'days', len(np.unique(d)), 'held', round(y.mean(), 4), 'constant', round(((const - y) ** 2).mean(), 5), 'place', round(LB.mean(), 5))
for nm, cols in (('NIFTY', [0]), ('AGE', [1]), ('ARRIVAL', [2]), ('all three', [0, 1, 2])):
    p = lodo(np.c_[X, A[:, cols]]); g = LB - (p - y) ** 2; dd = byday(g, d); mu = np.nanmean(np.c_[X, A[:, cols]], 0); F = np.c_[X, A[:, cols]]; F = np.where(np.isnan(F), mu, F)
    _, b = fit(F, y, F[:2]); print(f'  {nm:10s} gain per day {dd.mean()*1e5:7.1f}e-5  range', np.round(np.quantile(boot(dd), [.025, .975]) * 1e5, 1), 'better on', (dd > 0).sum(), 'of 22 | weights per 1 sd', np.round(b[7:], 3))
F = np.where(np.isnan(A), np.nanmean(A, 0), A)
for j, nm in enumerate(('NIFTY', 'AGE', 'ARRIVAL')):
    q = np.array_split(np.argsort(F[:, j], kind='stable'), 4); print('  ', nm, 'quarters, held minus place model:', [f'{100*(y[k]-base[k]).mean():+.1f}' for k in q])
