"""Closing checks: (a) my three additions against useless numbers; (b) no-teaching ruler against the document's 19-number model; (c) are NIFTY readings equal where a real and an ordinary contact share the moment."""
from lib18 import *
t = load(); A = np.load(H + 'add.npz'); d = t['K_day']; y = t['K_y']; tr = d < SPLIT; te = ~tr; r = np.random.default_rng(77); X = t['K_X'][:, :6]; Z = A['A']; Z = np.where(np.isnan(Z), np.nanmean(Z[tr], 0), Z)
p0, _ = fit(X[tr], y[tr], X[te]); L0 = (p0 - y[te]) ** 2; real = np.load(H + 'c2_result.npz')['dd'].mean(); U = []
for _ in range(1000):
    e = Z.copy(); e[tr] = np.roll(Z[tr], r.integers(60, tr.sum() - 60), 0); e[te] = np.roll(Z[te], r.integers(60, te.sum() - 60), 0); M = np.c_[X, e]; p, _ = fit(M[tr], y[tr], M[te]); U.append(byday(L0 - (p - y[te]) ** 2, d[te]).mean())
U = np.array(U) * 1e5; print('(a) three useless numbers: middle', round(np.median(U), 1), np.round(np.quantile(U, [.025, .975]), 1), '| real', round(real * 1e5, 1), '| useless as good or better in', round(100 * (U >= real * 1e5).mean(), 1), '%')
z, u, last = t['K_X'][:, 0], t['K_X'][:, 1], t['K_X'][:, 11]; ru = np.clip(.5 + (z + last / 2) / (4 + u + 1.5 * A['rms1']), 0, 1); LE = (t['K_doc'][te, 2] - y[te]) ** 2; g = byday(LE - (ru[te] - y[te]) ** 2, d[te]); print('(b) ruler', round(((ru[te] - y[te]) ** 2).mean(), 5), 'against 19 numbers', round(LE.mean(), 5), 'gain', round(g.mean() * 1e5, 0), np.round(np.quantile(boot(g), [.025, .975]) * 1e5, 0), (g > 0).sum(), 'of 18')
e1 = [i for i in np.array_split(np.argsort(ru[te], kind='stable'), 4)]; print('    December quarters of the ruler: says/came', [f'{100*ru[te][i].mean():.0f}/{100*y[te][i].mean():.0f}' for i in e1])
S = np.load(H + 'starts.npz'); idx = {(a, b, round(float(c), 3)): i for i, (a, b, c) in enumerate(zip(S['day'], S['key'], S['t']))}; O = {}
for f in sorted(os.listdir(H + 'ord')):
    for v in np.load(H + 'ord/' + f)['v']: O[(int(v[0]), int(v[1]))] = v
df = []
for i in range(len(y)):
    n = idx.get((t['K_day'][i], t['K_key'][i], round(float(t['K_t'][i]), 3))); v = O.get((n, int(t['K_X'][i, 2])))
    if v is not None and v[17] == A['con'][i] and np.isfinite(v[14]) and np.isfinite(A['A'][i, 0]): df.append((v[14], A['A'][i, 0], np.arcsinh(v[15] / max(v[16], .05)), A['A'][i, 2]))
df = np.array(df); print('(c) same second, same option and side:', len(df), 'pairs; largest gap NIFTY', np.abs(df[:, 0] - df[:, 1]).max(), 'ARRIVAL', np.nanmax(np.abs(df[:, 2] - df[:, 3])))
