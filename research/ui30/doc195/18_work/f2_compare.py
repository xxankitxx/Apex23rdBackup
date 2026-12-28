"""Real lines against ordinary lines: is anything here about levels?  (All comparisons listed in the report, section E.)"""
from lib18 import *
t = load(); A = np.load(H + 'add.npz'); t0 = time.time(); r = np.random.default_rng(3)
V = []; DD = []
for f in sorted(os.listdir(H + 'ord')):
    q = np.load(H + 'ord/' + f); V.append(q['v']); DD += [f[:-4]] * len(q['v'])
V = np.concatenate(V); DD = np.array(DD); C = 'start sup pe exp D line width contact_s res held z u last rms1 nifty toward10 usual10 sec'.split(); c = {k: i for i, k in enumerate(C)}
print('ordinary contacts', len(V), 'already through at contact', int((V[:, c['res']] == 0).sum())); k = V[:, c['res']] > 0; V, DD = V[k], DD[k]
rl = dict(d=t['K_day'], y=t['K_y'], z=t['K_X'][:, 0], u=t['K_X'][:, 1], last=t['K_X'][:, 11], rms=A['rms1'], sup=t['K_X'][:, 2], pe=t['K_X'][:, 4], exp=t['K_X'][:, 5], nif=A['A'][:, 0], arr=A['A'][:, 2])
od = dict(d=DD, y=V[:, c['held']], z=V[:, c['z']], u=V[:, c['u']], last=V[:, c['last']], rms=V[:, c['rms1']], sup=V[:, c['sup']], pe=V[:, c['pe']], exp=V[:, c['exp']], nif=V[:, c['nifty']], arr=np.arcsinh(V[:, c['toward10']] / np.maximum(V[:, c['usual10']], .05)))
for s in (rl, od):
    s['ruler'] = np.clip(.5 + (s['z'] + s['last'] / 2) / (4 + s['u'] + 1.5 * s['rms']), 0, 1); s['doc'] = np.clip(.5 + s['z'] / (4 + s['u']), 0, 1); s['P'] = np.c_[s['z'], s['u'], s['sup'], np.minimum(0, s['z']), s['pe'], s['exp']]
days = np.unique(rl['d']); assert (days == np.unique(od['d'])).all()
def sums(s, v): ix = np.searchsorted(days, s['d']); return np.bincount(ix, v, len(days)), np.bincount(ix, minlength=len(days)).astype(float)
W = r.integers(0, len(days), (10000, len(days)))
def diff(v1, v2, sc=100, dg=1):
    a, na = sums(rl, v1); b, nb = sums(od, v2); f = lambda i: (a[i].sum(-1) / na[i].sum(-1), b[i].sum(-1) / nb[i].sum(-1)); x, y_ = f(np.arange(len(days))); p, q = f(W); return f'real {sc*x:.{dg}f}, ordinary {sc*y_:.{dg}f}, difference {sc*(x-y_):+.{dg}f} ({np.quantile(p-q, .025)*sc:+.{dg}f} to {np.quantile(p-q, .975)*sc:+.{dg}f})'
print('visits', len(rl['y']), len(od['y'])); print('held share', diff(rl['y'], od['y'])); print('place in the zone (widths)', diff(rl['z'], od['z'], 1, 3))
print('1 held minus ruler', diff(rl['y'] - rl['ruler'], od['y'] - od['ruler']))
for nm, m1, m2 in (('support', rl['sup'] == 1, od['sup'] == 1), ('resistance', rl['sup'] == 0, od['sup'] == 0), ('early', rl['d'] < SPLIT, od['d'] < SPLIT), ('December', rl['d'] >= SPLIT, od['d'] >= SPLIT)):
    a = {k_: v[m1] for k_, v in rl.items()}; b = {k_: v[m2] for k_, v in od.items()}; dd = np.unique(a['d']); i1, i2 = np.searchsorted(dd, a['d']), np.searchsorted(dd, b['d']); s1, n1, s2, n2 = np.bincount(i1, a['y'] - a['ruler'], len(dd)), np.bincount(i1, minlength=len(dd)), np.bincount(i2, b['y'] - b['ruler'], len(dd)), np.bincount(i2, minlength=len(dd)); w = r.integers(0, len(dd), (10000, len(dd))); g = 100 * (s1[w].sum(1) / n1[w].sum(1) - s2[w].sum(1) / n2[w].sum(1)); print('   ', nm, f'{100*(s1.sum()/n1.sum()):+.1f} against {100*(s2.sum()/n2.sum()):+.1f}, difference {100*(s1.sum()/n1.sum()-s2.sum()/n2.sum()):+.1f} ({np.quantile(g,.025):+.1f} to {np.quantile(g,.975):+.1f})')
print('3 squared error: ruler', diff((rl['ruler'] - rl['y']) ** 2, (od['ruler'] - od['y']) ** 2, 1, 5)); print('  document formula', diff((rl['doc'] - rl['y']) ** 2, (od['doc'] - od['y']) ** 2, 1, 5)); print('  constant', round(rl['y'].var(), 5), round(od['y'].var(), 5))
for nm, s in (('real', rl), ('ordinary', od)):
    q = np.array_split(np.argsort(s['ruler'], kind='stable'), 4); print('   ', nm, 'quarters of the ruler: says/came', [f"{100*s['ruler'][i].mean():.0f}/{100*s['y'][i].mean():.0f}" for i in q])
# 2 weight of the last trade, on top of place, per width (not per sd), whole days drawn again
def wt(s, idx=None):
    X = np.c_[s['P'], s['last']]; y = s['y']; 
    if idx is not None: X, y = X[idx], y[idx]
    _, b = fit(X, y, X[:1]); return b[7] / X[:, 6].std()
for s in (rl, od): s['by'] = [np.flatnonzero(s['d'] == u) for u in days]
B = [];
for w in W[:400]: B.append((wt(rl, np.concatenate([rl['by'][i] for i in w])), wt(od, np.concatenate([od['by'][i] for i in w]))))
B = np.array(B); print('2 weight of last trade per width: real', round(wt(rl), 3), rng95(B[:, 0]), 'ordinary', round(wt(od), 3), rng95(B[:, 1]), 'difference', rng95(B[:, 0] - B[:, 1]))
# 4 NIFTY and ARRIVAL at ordinary lines, taught early, December
s = od; tr = s['d'] < SPLIT; te = ~tr; p0, _ = fit(s['P'][tr], s['y'][tr], s['P'][te]); L0 = (p0 - s['y'][te]) ** 2; print('4 ordinary lines: teaching', tr.sum(), 'December', te.sum(), 'place error', round(L0.mean(), 5))
for nm, cols in (('NIFTY', ['nif']), ('ARRIVAL', ['arr']), ('both', ['nif', 'arr'])):
    Z = np.column_stack([np.where(np.isfinite(s[k_]), s[k_], np.nanmean(s[k_][tr])) for k_ in cols]); p, b = fit(np.c_[s['P'], Z][tr], s['y'][tr], np.c_[s['P'], Z][te]); g = byday(L0 - (p - s['y'][te]) ** 2, s['d'][te]); print('   ', nm, 'gain', round(g.mean() * 1e5, 1), np.round(np.quantile(boot(g), [.025, .975]) * 1e5, 0), f'{(g > 0).sum()}/18', 'weights', np.round(b[7:], 3))
Z = s['last'][:, None]; p, b = fit(np.c_[s['P'], Z][tr], s['y'][tr], np.c_[s['P'], Z][te]); g = byday(L0 - (p - s['y'][te]) ** 2, s['d'][te]); print('    last trade', 'gain', round(g.mean() * 1e5, 1), np.round(np.quantile(boot(g), [.025, .975]) * 1e5, 0), f'{(g > 0).sum()}/18')
print(f'{time.time()-t0:.0f}s')
