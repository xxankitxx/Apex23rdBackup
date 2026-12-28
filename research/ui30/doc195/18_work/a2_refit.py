"""Own refit of the four models; compared with the document's stored forecasts."""
from lib18 import *
t = load(); t0 = time.time()
for tag, sets, ref in (('E', dict(geometry=5, expanded=17), None), ('K', dict(location=6, plus_queue=8, expanded=19), t['K_doc'])):
    X, y, d = t[tag + '_X'], t[tag + '_y'], t[tag + '_day']; tr = d < SPLIT; te = ~tr
    print(tag, 'teaching', tr.sum(), 'days', len(set(d[tr])), 'share', round(y[tr].mean(), 4), '| December', te.sum(), 'days', len(set(d[te])), 'share', round(y[te].mean(), 4))
    L = {'prior': (y[tr].mean() - y[te]) ** 2, 'December own rate': (y[te].mean() - y[te]) ** 2}; P = {}
    for i, (k, n) in enumerate(sets.items()):
        P[k], b = fit(X[tr][:, :n], y[tr], X[te][:, :n]); L[k] = (P[k] - y[te]) ** 2
        if ref is not None: print('   largest gap to the stored forecast', k, np.abs(P[k] - ref[te, i]).max())
        print('   ', k, 'weights', np.round(b, 3))
    for k in L: print('  Brier', k, round(L[k].mean(), 6))
    base = L['geometry' if tag == 'E' else 'location']
    for k in list(sets)[1:]:
        dd = byday(base - L[k], d[te]); print('  ', k, 'per-day gain', round(dd.mean(), 6), rng95(boot(dd)), 'better on', (dd > 0).sum()); print('   days', np.round(dd * 1000, 1))
print(f'{time.time()-t0:.1f}s')
