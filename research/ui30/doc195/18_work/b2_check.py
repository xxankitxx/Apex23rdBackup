"""My readings against the document's (195K); then how complete my three additions are. No outcomes."""
from lib18 import *
t = load(); n = len(t['K_y']); V = None
for f in sorted(os.listdir(H + 'feat')):
    z = np.load(H + 'feat/' + f)
    if V is None: V = np.full((n, z['v'].shape[1]), np.nan); got = np.zeros(n, bool)
    V[z['row']] = z['v']; got[z['row']] = True
import re
NAMES = eval(re.search(r"NAMES = (\[.*?\])", open(H + 'b1_extract.py').read()).group(1)); c = {k: i for i, k in enumerate(NAMES)}
print('visits with my readings', got.sum(), 'of', n)
for k, j in (('distance', 0), ('spread', 1), ('queue', 6), ('queue_change', 8), ('speed', 9), ('step', 10), ('stretch', 11), ('own', 12), ('opposite', 13)):
    d = np.abs(V[:, c[k]] - t['K_X'][:, j]); print(f'  {k:13s} largest gap {np.nanmax(d):.5f}  rows off by more than 0.0001: {(d > 1e-4).sum()}')
P = dict(np.load(H + 'tables.npz')) if False else None
lab = t['K_label']; day = t['K_day']; tr = day < SPLIT
con = V[:, c['contact']]; late = con >= 22500; unk = late | (V[:, c['n_age_now']] > 5) | (V[:, c['n_age_60']] > 5) | ~np.isfinite(V[:, c['n_now']]) | ~np.isfinite(V[:, c['n_60']])
sgn = np.where(t['K_X'][:, 2] == 1, 1, -1) * np.where(t['K_X'][:, 4] == 1, -1, 1)
nif = np.where(unk, np.nan, (V[:, c['n_now']] - V[:, c['n_60']]) * sgn)
age = np.log1p((con - V[:, c['made']]) / 60); us = np.maximum(V[:, c['usual10']], .05); arr = np.arcsinh(V[:, c['toward10']] / us)
print('contacts from 15:15:', late.sum(), ' NIFTY unknown:', unk.sum(), 'teaching', (unk & tr).sum(), 'December', (unk & ~tr).sum())
print('per day NIFTY unknown over 5 %:', {str(d): int(unk[day == d].sum()) for d in np.unique(day) if unk[day == d].mean() > .05})
print('AGE unknown', np.isnan(age).sum(), 'how', {int(k): int((V[:, c['made_how']] == k).sum()) for k in (0, 1, 2, 3)}, 'gap over quarter width', int((V[:, c['made_gap']] > .25 * t['K_width']).sum()))
for s in ('swing', 'day', 'opening', 'prior'):
    m = t['K_src'] == s; print('  ', s, m.sum(), 'unknown', int(np.isnan(age[m]).sum()), 'minutes: quarter/middle/three quarters', np.round(np.nanquantile(np.expm1(age[m]), [.05, .25, .5, .75, .95]), 1), 'negative', int((np.expm1(age[m]) < 0).sum()))
print('ARRIVAL unknown', np.isnan(arr).sum(), 'fewer than 300 pairs', int((V[:, c['pairs10']] < 300).sum()))
for nm, x in (('NIFTY points', nif), ('AGE log', age), ('ARRIVAL asinh', arr), ('ratio', np.sinh(arr)), ('usual10 Rs', us)):
    print(' ', nm, 'teaching', np.round(np.nanquantile(x[tr], [.01, .05, .25, .5, .75, .95, .99]), 2), 'December', np.round(np.nanquantile(x[~tr], [.01, .05, .25, .5, .75, .95, .99]), 2))
A = np.c_[nif, age, arr]; ok = np.isfinite(A).all(1); print('all three known', ok.sum()); print('correlation among them and with place', np.round(np.corrcoef(np.c_[A, t['K_X'][:, 0], t['K_X'][:, 9]][ok].T), 2).tolist())
np.savez_compressed(H + 'add.npz', A=A, rms1=V[:, c['rms1']], con=con, pur=V[:, c['purchase']], V=V)
