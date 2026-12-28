"""How large could an effect still be?  Best quarter minus worst quarter of each reading, held share after the place model, whole days drawn again. All 40 days; looked at after the single December look, for size only."""
from lib18 import *
t = load(); A = np.load(H + 'add.npz'); r = np.random.default_rng(11)
V = []; DD = []
for f in sorted(os.listdir(H + 'ord')): q = np.load(H + 'ord/' + f); V.append(q['v']); DD += [f[:-4]] * len(q['v'])
V = np.concatenate(V); DD = np.array(DD); C = 'start sup pe exp D line width contact_s res held z u last rms1 nifty toward10 usual10 sec'.split(); c = {k: i for i, k in enumerate(C)}; k = V[:, c['res']] > 0; V, DD = V[k], DD[k]
P1 = t['K_X'][:, :6]; P2 = np.c_[V[:, c['z']], V[:, c['u']], V[:, c['sup']], np.minimum(0, V[:, c['z']]), V[:, c['pe']], V[:, c['exp']]]
S = {'real lines': (t['K_day'], t['K_y'], P1, {'NIFTY 60 s': A['A'][:, 0], 'AGE': A['A'][:, 1], 'ARRIVAL': A['A'][:, 2], 'last trade': t['K_X'][:, 11], 'queue': t['K_X'][:, 6]}),
     'ordinary': (DD, V[:, c['held']], P2, {'NIFTY 60 s': V[:, c['nifty']], 'ARRIVAL': np.arcsinh(V[:, c['toward10']] / np.maximum(V[:, c['usual10']], .05)), 'last trade': V[:, c['last']]})}
days = np.unique(t['K_day']); W = r.integers(0, len(days), (10000, len(days)))
def bw(d, res, x):
    m = np.isfinite(x); d, res, x = d[m], res[m], x[m]; q1, q3 = np.quantile(x, [.25, .75]); ix = np.searchsorted(days, d); hi, lo = x >= q3, x <= q1; f = lambda s: (np.bincount(ix[s], res[s], len(days)), np.bincount(ix[s], minlength=len(days)))
    (a, na), (b, nb) = f(hi), f(lo); g = lambda w: 100 * (a[w].sum(-1) / na[w].sum(-1) - b[w].sum(-1) / nb[w].sum(-1)); z = g(W); return g(np.arange(len(days))), *np.quantile(z, [.025, .975])
R_ = {}
for nm, (d, y, P, X) in S.items():
    p, _ = fit(P, y, P); res = y - p; R_[nm] = (d, res, X)
    for k_, x in X.items(): e = bw(d, res, x); print(f'{nm:11s} {k_:11s} best minus worst quarter {e[0]:+5.1f} points ({e[1]:+.1f} to {e[2]:+.1f})')
for k_ in ('NIFTY 60 s', 'ARRIVAL', 'last trade'):
    d = np.r_[R_['real lines'][0], R_['ordinary'][0]]; res = np.r_[R_['real lines'][1], R_['ordinary'][1]]; x = np.r_[R_['real lines'][2][k_], R_['ordinary'][2][k_]]; e = bw(d, res, x); print(f'both        {k_:11s} best minus worst quarter {e[0]:+5.1f} points ({e[1]:+.1f} to {e[2]:+.1f})')
# the document's own forecasts: best quarter minus worst quarter in December
for tag, nb in (('E', 5), ('K', 6)):
    X, y, d = t[tag + '_X'], t[tag + '_y'], t[tag + '_day']; tr = d < SPLIT; te = ~tr; u, ix = np.unique(d[te], return_inverse=True); w = r.integers(0, len(u), (10000, len(u)))
    for nm, M in (('place', X[:, :nb]), ('expanded', X)):
        p, _ = fit(M[tr], y[tr], M[te]); q = np.argsort(p, kind='stable'); n = len(p) // 4; hi, lo = np.zeros(len(p), bool), np.zeros(len(p), bool); hi[q[-n:]] = True; lo[q[:n]] = True; f = lambda s: (np.bincount(ix[s], y[te][s], len(u)), np.bincount(ix[s], minlength=len(u))); (a, na), (b, nb_) = f(hi), f(lo); g = lambda k: 100 * (a[k].sum(-1) / na[k].sum(-1) - b[k].sum(-1) / nb_[k].sum(-1)); z = g(w); print('from entry' if tag == 'E' else 'at contact', nm, f'December best minus worst quarter {g(np.arange(len(u))):+.1f} ({np.quantile(z,.025):+.1f} to {np.quantile(z,.975):+.1f}); forecast said {100*(p[hi].mean()-p[lo].mean()):+.1f}')
