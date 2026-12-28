"""Reproduce every figure of 6.2 rows 2 and 3, 'Defence', 'At contact' from the files 195J and 195K."""
from lib18 import *
J = pd.read_csv(D + '195J_DECEMBER_VALIDATION_25DEC.csv', encoding='utf-8-sig')
print('J rows', len(J), 'days', J.session.nunique(), J.session.min(), J.session.max())
print(J.outcome.value_counts().to_dict())
d = J[J.outcome.isin(['held', 'broke'])]; y = (d.outcome == 'held').values * 1.
print('\nHOLD FROM ENTRY  cases', len(d), 'held share', round(y.mean(), 4), 'days', d.session.nunique())
L = {k: (d['defence_' + k].values - y) ** 2 for k in ('prior', 'geometry', 'expanded')}
for k in L: print('  Brier', k, round(L[k].mean(), 6), ' prior freq' if k == 'prior' else '', round(d['defence_' + k].mean(), 4))
u, dd = byday(L['geometry'] - L['expanded'], d.session.values)
s = np.random.default_rng(195).choice(dd, (5000, len(dd)), replace=True).mean(1)
print('  expanded minus geometry skill per day', round(dd.mean(), 6), np.round(np.quantile(s, [.025, .975]), 6), 'days better', (dd > 0).sum(), 'of', len(dd))
o = np.argsort(d.defence_expanded.values, kind='stable')
for b in np.array_split(o, 4): print('  quarter', len(b), 'said', round(d.defence_expanded.values[b].mean(), 3), 'came', round(y[b].mean(), 3))
o = np.argsort(d.defence_geometry.values, kind='stable')
for b in np.array_split(o, 4): print('  geometry quarter', len(b), 'said', round(d.defence_geometry.values[b].mean(), 3), 'came', round(y[b].mean(), 3))
K = pd.read_csv(D + '195K_AT_CONTACT_25DEC.csv', encoding='utf-8-sig')
print('\nK rows', len(K), 'teaching', (K.session < SPLIT).sum(), 'December', (K.session >= SPLIT).sum())
tr = K[K.session < SPLIT]; e = K[K.session >= SPLIT]; y = (e.outcome == 'held').values * 1.; pr = (tr.outcome == 'held').mean()
print('HOLD AT CONTACT cases', len(e), 'held', round(y.mean(), 4), 'teaching freq', round(pr, 4), 'days', e.session.nunique())
G = np.clip(.5 + e.distance / (4 + e.spread), 0, 1).values
P = dict(prior=np.full(len(e), pr), location=e.location.values, plus_queue=e.plus_queue.values, expanded=e.expanded.values, formula=G)
B = {k: (P[k] - y) ** 2 for k in P}
for k in B: print('  Brier', k, round(B[k].mean(), 6))
for k in ('plus_queue', 'expanded', 'formula'):
    u, dd = byday(B['location'] - B[k], e.session.values); s = np.random.default_rng(195).choice(dd, (5000, len(dd)), replace=True).mean(1)
    print('  against location:', k, round(dd.mean(), 6), np.round(np.quantile(s, [.025, .975]), 6), 'days better', (dd > 0).sum(), 'of', len(dd))
u, dd = byday(B['formula'] - B['expanded'], e.session.values); print('  expanded against formula', round(dd.mean(), 6), np.round(np.quantile(boot(dd), [.025, .975]), 6), (dd > 0).sum())
m = np.abs(e.distance.values) < .5
print('  middle contacts', m.sum(), 'held', int(y[m].sum()), round(y[m].mean(), 4), 'location', round(B['location'][m].mean(), 5), 'expanded', round(B['expanded'][m].mean(), 5), 'formula', round(B['formula'][m].mean(), 5), 'prior', round(B['prior'][m].mean(), 5), 'constant .5', .25)
for nm in ('location', 'expanded'):
    for b in np.array_split(np.argsort(P[nm], kind='stable'), 4): print('  quarter', nm, len(b), 'said', round(P[nm][b].mean(), 3), 'came', round(y[b].mean(), 3))
for sd in ('support', 'resistance'):
    m = (e.side == sd).values; print(' ', sd, m.sum(), round(y[m].mean(), 4), {k: round(B[k][m].mean(), 5) for k in B})
print('  resolution_s 0 in K:', (K.resolution_s == 0).sum())
