"""The same three readings at the second of the purchase, for the forecast FROM ENTRY. October and November only; December is not opened. Last known second = the one before the purchase."""
from lib18 import *
import gc
t0 = time.time(); PX = R + 'research/books25dec/px/'; rows = [r for r in csv.DictReader(open(D + '195E_FROZEN_OPTION_LEVEL_CONTACTS_25DEC.csv', encoding='utf-8-sig')) if r['outcome'] in ('held', 'broke') and r['session'] < SPLIT]
out = H + 'entry_early.npz'
done = dict(np.load(out)) if os.path.exists(out) else {}
for day in sorted({r['session'] for r in rows}):
    if day in done: continue
    if time.time() - t0 > 45: print('budget used, next', day); break
    q = np.load(PX + day + '.npz', allow_pickle=False); keys = {str(k): i for i, k in enumerate(q['keys'])}; a = q['a']; age = q['age']; base = int(q['base']); sp = np.round(a[keys['NIFTY|SPOT'], :, 0].astype(float), 2); sa = age[keys['NIFTY|SPOT']]; V = []; cache = {}
    for r in [r for r in rows if r['session'] == day]:
        k = r['key']; s = 1 if r['side'] == 'support' else -1; L = float(r['level']); w = float(r['width']); p = int(float(r['level_epoch'])) - base; e = p - 1; lab = r['label']
        if k not in cache:
            l, b, bq, o, oq = np.round(a[keys[k]].astype(float), 2).T
            with np.errstate(invalid='ignore'): ok = (age[keys[k]] == 0) & (b > 0) & (o >= b) & (bq > 0) & (oq > 0) & (o <= b * 1.05)
            nb = len(l) // 60; lm = l[:nb * 60].reshape(nb, 60); hi = np.where(np.isnan(lm).all(1), np.nan, np.max(np.where(np.isnan(lm), -1, lm), 1)); lo = np.where(np.isnan(lm).all(1), np.nan, np.min(np.where(np.isnan(lm), 1e9, lm), 1)); cache[k] = l, ok, np.where(ok, (b + o) / 2, np.nan), hi, lo
        l, ok, mid, hi, lo = cache[k]; made = np.nan
        if lab.startswith('prior'): made = 900 - 375 * 60
        elif lab.startswith('swing'):
            E_ = hi if 'high' in lab else -lo; T = L if 'high' in lab else -L; mm = np.arange(15, p // 60 - 2)
            if len(mm):
                g = np.abs(E_[mm] - T); near = g <= w + 1e-9; piv = np.array([j >= 17 and E_[j] > max(E_[j - 1], E_[j - 2], E_[j + 1], E_[j + 2]) for j in mm]) & near
                if piv.any(): j = np.flatnonzero(piv); j = j[g[j] <= g[j].min() + .025][-1]; made = (mm[j] + 1) * 60
                elif near.any(): made = (mm[np.flatnonzero(g <= g[near].min() + .001)[-1]] + 1) * 60
        else:
            g = np.abs(l[900:(min(1800, p + 1) if lab.startswith('OR') else p + 1)] - L)
            if len(g) and np.isfinite(g).any() and np.nanmin(g) <= w + 1e-9: made = 900 + int(np.flatnonzero(g <= np.nanmin(g) + .001)[0])
        nif = (sp[e] - sp[e - 60]) * s * (-1 if r['rr'] == 'PE' else 1) if p < 22500 and sa[e] <= 5 and sa[e - 60] <= 5 else np.nan
        x = np.flatnonzero(ok[e - 3:e + 1]); y_ = np.flatnonzero(ok[e - 13:e - 9]); h0 = max(910, e - 610); u = np.abs(mid[h0:e - 9] - mid[h0 - 10:e - 19]); u = u[np.isfinite(u)]
        arr = np.arcsinh(-s * (mid[e - 3 + x[-1]] - mid[e - 13 + y_[-1]]) / max(.05, np.median(u))) if len(x) and len(y_) and len(u) >= 60 else np.nan
        V.append((nif, np.log1p((p - made) / 60), arr))
    done[day] = np.array(V); print(day, len(V), f'{time.time()-t0:.0f}s', flush=True); del a, q; gc.collect()
np.savez_compressed(out, **done)
if len(done) == len({r['session'] for r in rows}):
    t = load(); tr = t['E_day'] < SPLIT; X, y, d = t['E_X'][tr], t['E_y'][tr], t['E_day'][tr]; A = np.concatenate([done[u] for u in sorted(done)]); assert (d == np.array([r['session'] for r in rows])).all() and (np.diff([int(x.replace('-', '')) for x in d]) >= 0).all()
    print('unknown', np.isnan(A).sum(0), 'of', len(A)); A0 = A
    def lodo(M):
        p = np.zeros(len(y))
        for u in np.unique(d): a = d != u; mu = np.nanmean(M[a], 0); F = np.where(np.isnan(M), mu, M); p[~a], _ = fit(F[a], y[a], F[~a])
        return p
    b0 = lodo(X[:, :5]); LB = (b0 - y) ** 2; ct = np.zeros(len(y))
    for u in np.unique(d): ct[d == u] = y[d != u].mean()
    k = byday((ct - y) ** 2 - LB, d); print('place against constant', round(k.mean() * 1e5, 1), np.round(np.quantile(boot(k), [.025, .975]) * 1e5, 1), (k > 0).sum(), 'of 22')
    for nm, c in (('NIFTY', [0]), ('AGE', [1]), ('ARRIVAL', [2]), ('all three', [0, 1, 2])):
        k = byday(LB - (lodo(np.c_[X[:, :5], A[:, c]]) - y) ** 2, d); print(f'  {nm:10s} gain {k.mean()*1e5:6.1f}e-5', np.round(np.quantile(boot(k), [.025, .975]) * 1e5, 1), 'better on', (k > 0).sum(), 'of 22')
