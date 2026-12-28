"""Could a learner that bends and combines readings find what the straight one misses?  October and November only, one day left out, one setting
(boosted trees: depth 3, 100 trees, step 0.05, at least 50 visits a leaf). Own small code in numpy: loading sklearn alone took over four minutes today."""
from lib18 import *
t = load(); A = np.load(H + 'add.npz'); d = t['K_day']; tr = d < SPLIT; X = np.c_[t['K_X'], A['A'], A['rms1']][tr]; y = t['K_y'][tr]; d = d[tr]; t0 = time.time()
z, u, last, rms = X[:, 0], X[:, 1], X[:, 11], X[:, 22]; ru = np.clip(.5 + (z + last / 2) / (4 + u + 1.5 * rms), 0, 1); LR = (ru - y) ** 2; NB = 32
def codes(F, M):
    out = np.zeros(M.shape, np.int64)
    for j in range(F.shape[1]): c = np.unique(np.nanquantile(F[:, j], np.linspace(0, 1, NB)[1:-1])); out[:, j] = np.where(np.isnan(M[:, j]), 0, 1 + np.searchsorted(c, M[:, j], side='left'))
    return out
def boost(CF, yf, CT, n=100, rate=.05, depth=3, leaf=50):
    F = CF.shape[1]; off = np.arange(F) * (NB + 1); K = CF + off; b0 = math.log(yf.mean() / (1 - yf.mean())); s, r = np.full(len(yf), b0), np.full(len(CT), b0)
    for _ in range(n):
        p = 1 / (1 + np.exp(-s)); g, h = p - yf, p * (1 - p); nodes = [(np.arange(len(yf)), np.arange(len(CT)), 0)]
        while nodes:
            i, k, dp = nodes.pop(); G, H_ = g[i].sum(), h[i].sum(); best = 0
            if dp < depth and len(i) >= 2 * leaf:
                c = K[i].ravel(); m = F * (NB + 1); sg, sh, sn = (np.bincount(c, w, m).reshape(F, NB + 1).cumsum(1)[:, :-1] for w in (np.repeat(g[i], F), np.repeat(h[i], F), None))
                ok = (sn >= leaf) & (len(i) - sn >= leaf); gain = np.where(ok, sg ** 2 / (sh + 1) + (G - sg) ** 2 / (H_ - sh + 1) - G * G / (H_ + 1), -1); q = np.unravel_index(gain.argmax(), gain.shape); best = gain[q]
            if best > 1e-9: a = CF[i, q[0]] <= q[1]; b = CT[k, q[0]] <= q[1]; nodes += [(i[a], k[b], dp + 1), (i[~a], k[~b], dp + 1)]
            else: v = -rate * G / (H_ + 1); s[i] += v; r[k] += v
    return 1 / (1 + np.exp(-r))
chk = np.random.default_rng(0); xx = chk.normal(size=(1500, 3)); yy = (chk.random(1500) < 1 / (1 + np.exp(-2 * xx[:, 0] * xx[:, 1]))) * 1.; cc = codes(xx[:1000], xx); pp = boost(cc[:1000], yy[:1000], cc[1000:]); print('self-check, a planted combination: error', round(((pp - yy[1000:]) ** 2).mean(), 4), 'against constant', round(yy[1000:].var(), 4), f'{time.time()-t0:.0f}s', flush=True)
P = {'trees, 23 readings': X, 'trees, 23 readings and the ruler': np.c_[X, ru]}; R_ = {k: np.zeros(len(y)) for k in P}
SV = H + 'trees_part.npz'; part = dict(np.load(SV)) if os.path.exists(SV) else {}          # runs in pieces of about 45 seconds
for v in np.unique(d):
    a = d != v
    for j, (k, M) in enumerate(P.items()):
        kk = f'{v}_{j}'
        if kk not in part:
            if time.time() - t0 > 45: np.savez(SV, **part); print('piece done', len(part), 'of 44'); sys.exit()
            part[kk] = boost(codes(M[a], M[a]), y[a], codes(M[a], M[~a]))
        R_[k][~a] = part[kk]
np.savez(SV, **part)
Z = np.where(np.isnan(X), np.nanmean(X, 0), X); lr = np.log(np.clip(ru, .02, .98) / (1 - np.clip(ru, .02, .98))); lin = np.zeros(len(y))
for v in np.unique(d): a = d != v; lin[~a], _ = fit(np.c_[lr, Z][a], y[a], np.c_[lr, Z][~a])
R_['straight model, ruler and 23 readings'] = lin; print('visits', len(y), 'constant', round(y.var(), 5), 'ruler', round(LR.mean(), 5))
for k, x in R_.items(): g = byday(LR - (x - y) ** 2, d); print(f'  {k:38s} {((x-y)**2).mean():.5f} gain over the ruler {g.mean()*1e5:.0f}e-5', np.round(np.quantile(boot(g), [.025, .975]) * 1e5, 0), 'better on', (g > 0).sum(), 'of 22')
