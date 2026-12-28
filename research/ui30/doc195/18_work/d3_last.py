"""Hindsight, on the one reading that stood out of 13 (last trade against the middle of the quote): is it a better ruler, or defence?"""
from lib18 import *
t = load(); X, y, d = t['K_X'], t['K_y'], t['K_day']; tr = d < SPLIT; te = ~tr; z, u, st = X[:, 0], X[:, 1], X[:, 11]; rms = np.load(H + 'add.npz')['rms1']; r = np.random.default_rng(7)
q = [.01, .05, .25, .5, .75, .95, .99]
print('last minus middle, in widths, plus = away from the line:', np.round(np.quantile(st, q), 2), '| outside the quote', round(100 * (np.abs(st) > u / 2 + .001).mean(), 1), '% of visits; far (over 1 width)', round(100 * (np.abs(st) > 1).mean(), 1), '%')
def dec(M): return fit(M[tr], y[tr], M[te])
P = X[:, :6].copy(); a0, b0 = dec(P); L0 = (a0 - y[te]) ** 2; f0 = np.clip(.5 + z / (4 + u), 0, 1); LF = (f0[te] - y[te]) ** 2
def show(n, p, ref=L0):
    L = (p - y[te]) ** 2; k = byday(ref - L, d[te]); print(f'  {n:46s} {L.mean():.5f} | gain {k.mean()*1e5:6.1f} {np.round(np.quantile(boot(k), [.025, .975])*1e5, 0)} {(k > 0).sum()}/18')
print('December error (taught early):'); show('place (document)', a0); show('formula, no teaching (document)', f0[te])
show('place + last trade', dec(np.c_[P, st])[0])
xb = z + st / 2; Q = P.copy(); Q[:, 0] = xb; Q[:, 3] = np.minimum(0, xb); show('place measured on average of middle and last', dec(Q)[0])
show('  the same + last trade', dec(np.c_[Q, st])[0])
xl = z + st; Q2 = P.copy(); Q2[:, 0] = xl; Q2[:, 3] = np.minimum(0, xl); show('place measured on the last trade only', dec(Q2)[0])
show('formula on average of middle and last', np.clip(.5 + xb / (4 + u), 0, 1)[te]); show('formula of agent 14 (step size counted)', np.clip(.5 + z / (4 + u + 1.5 * rms), 0, 1)[te]); show('  the same on average of middle and last', np.clip(.5 + xb / (4 + u + 1.5 * rms), 0, 1)[te])
show('all 19 but last trade', dec(np.delete(X, 11, 1))[0])
pe, _ = fit(P[tr], y[tr], P); inside = np.abs(st) <= u / 2 + .001
for nm, s in (('early', tr), ('December', te)):
    k = np.array_split(np.argsort(np.where(s, st, np.inf), kind='stable')[:s.sum()], 4); print(nm, 'quarters of last-minus-middle: held minus place', [f'{100*(y[i]-pe[i]).mean():+.1f}' for i in k], '| only last inside the quote: weight', np.round(fit(np.c_[P, st][s & inside], y[s & inside], P[:0].reshape(0, 6) if False else np.c_[P, st][:1])[1][7], 3), 'n', (s & inside).sum(), '| last outside the quote: weight', np.round(fit(np.c_[P, st][s & ~inside], y[s & ~inside], np.c_[P, st][:1])[1][7], 3), 'n', (s & ~inside).sum())
m = te & (np.abs(z) < .5); p1 = np.zeros(len(y)); p1[te] = dec(np.c_[P, st])[0]; print('middle contacts', m.sum(), 'place', round(((pe[m] - y[m]) ** 2).mean(), 5), 'with last trade', round(((p1[m] - y[m]) ** 2).mean(), 5))
# useless-number yardstick for this one reading, counted for 13 looks
o = byday(L0 - (dec(np.c_[P, st])[0] - y[te]) ** 2, d[te]).mean(); U = []
for _ in range(2000):
    a = st.copy(); a[tr] = np.roll(st[tr], r.integers(60, tr.sum() - 60)); a[te] = np.roll(st[te], r.integers(60, te.sum() - 60)); U.append(byday(L0 - (dec(np.c_[P, a])[0] - y[te]) ** 2, d[te]).mean())
U = np.array(U); print('one useless number: middle', round(np.median(U) * 1e5, 1), 'highest of 2,000', round(U.max() * 1e5, 1), '| real', round(o * 1e5, 1)); dd = byday(L0 - (dec(np.c_[P, st])[0] - y[te]) ** 2, d[te]); s = boot(dd, 100000, 3); print('range corrected for 13 looks (99.6 %)', np.round(np.quantile(s, [.05 / 26, 1 - .05 / 26]) * 1e5, 0), 't', round(dd.mean() / (dd.std(ddof=1) / 18 ** .5), 2))
