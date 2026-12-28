"""Hindsight: which of the document's 13 extra readings at contact carry the information that useless numbers do not?
Each alone (and in groups) on top of place. Two halves apart: early 22 days (one left out at a time) and December (taught on the early days)."""
from lib18 import *
t = load(); X, y, d = t['K_X'], t['K_y'], t['K_day']; tr = d < SPLIT; te = ~tr; t0 = time.time(); r = np.random.default_rng(5)
N = ['queue', 'queue x spread', 'queue change', 'speed 12 s', 'last-second step', 'last trade vs middle', 'own side size', 'other side size', 'queue at entry', 'seconds to contact', 'swing', 'prior', 'opening']
G = {n: [6 + i] for i, n in enumerate(N)}; G.update({'QUEUE group': [6, 7, 8, 12, 13, 14], 'PRICE group': [9, 10, 11], 'REST group': [15, 16, 17, 18], 'ALL 13': list(range(6, 19)), 'ALL but step': [i for i in range(6, 19) if i != 10]})
B = X[:, :6]
def dec(c): a, b = fit(np.c_[B[tr], X[tr][:, c]], y[tr], np.c_[B[te], X[te][:, c]]); return a, b
def lodo(M, s):
    p = np.zeros(s.sum()); yy, dd, MM = y[s], d[s], M[s]
    for u in np.unique(dd): a = dd != u; p[~a], _ = fit(MM[a], yy[a], MM[~a])
    return p
b0 = lodo(B, tr); a0, _ = fit(B[tr], y[tr], B[te]); LE = (b0 - y[tr]) ** 2; LD = (a0 - y[te]) ** 2
print('gain per day in 0.00001 over place alone; range over whole days')
for n, c in G.items():
    e = byday(LE - (lodo(np.c_[B, X[:, c]], tr) - y[tr]) ** 2, d[tr]) * 1e5; p, b = dec(c); q = byday(LD - (p - y[te]) ** 2, d[te]) * 1e5
    w1 = b[7:]; _, bb = fit(np.c_[B[te], X[te][:, c]], y[te], np.c_[B[te], X[te][:, c]][:2]); w2 = bb[7:]
    print(f'  {n:21s} early {e.mean():7.1f} {np.round(np.quantile(boot(e), [.025, .975]), 0)} {(e > 0).sum():2d}/22 | December {q.mean():7.1f} {np.round(np.quantile(boot(q), [.025, .975]), 0)} {(q > 0).sum():2d}/18', '| weight early, December', (np.round(w1, 2), np.round(w2, 2)) if len(c) == 1 else '', flush=True)
print(f'{time.time()-t0:.0f}s')
# what the step does, in plain shares: held minus the place model, by quarter of the step, both halves
for nm, s, p in (('early', tr, b0), ('December', te, a0)):
    st = X[s][:, 10]; q = np.array_split(np.argsort(st, kind='stable'), 4); print(nm, 'step quarters (widths)', [f'{st[k].min():.2f}..{st[k].max():.2f}: held {100*y[s][k].mean():.1f}, place says {100*p[k].mean():.1f}' for k in q])
