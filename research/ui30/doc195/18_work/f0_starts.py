"""Starts of the document (195E) with every recorded level of that purchase (195A), for the control with ordinary prices."""
from lib18 import *
t0 = time.time(); S = {}; dist = {'support': [], 'resistance': []}
for r in csv.DictReader(open(D + '195E_FROZEN_OPTION_LEVEL_CONTACTS_25DEC.csv', encoding='utf-8-sig')):
    dist[r['side']].append(float(r['distance_w'])); S.setdefault((r['session'], r['key'], r['level_epoch']), (r['book'], r['row'], float(r['prior_mid']), float(r['width']), r['rr'] == 'PE', int(r['expiry_day'])))
want = {(k[0], v[0], v[1]): k for k, v in S.items()}; LV = {}
rd = csv.reader(open(D + '195A_RECORDED_LEVELS_25DEC.csv', encoding='utf-8-sig')); hd = next(rd); c = {k: i for i, k in enumerate(hd)}
for r in rd:
    k = (r[c['session']], r[c['book']], r[c['row']])
    if k in want:
        f = lambda s: [float(x.split(' ')[0]) for x in s.split(' / ') if x]; LV[want[k]] = (f(r[c['sup_labels']]), f(r[c['res_labels']]))
ks = sorted(S); print('starts', len(ks), 'with levels found', len(LV), 'real distances', {k: len(v) for k, v in dist.items()}, f'{time.time()-t0:.0f}s')
L = np.full((len(ks), 8), np.nan)
for i, k in enumerate(ks):
    a, b = LV[k]; L[i, :len(a[:4])] = a[:4]; L[i, 4:4 + len(b[:4])] = b[:4]
np.savez_compressed(H + 'starts.npz', day=np.array([k[0] for k in ks]), key=np.array([k[1] for k in ks]), t=np.array([float(k[2]) for k in ks]), mid=np.array([S[k][2] for k in ks]), w=np.array([S[k][3] for k in ks]), pe=np.array([S[k][4] for k in ks]), exp=np.array([S[k][5] for k in ks]), L=L, ds=np.array(dist['support']), dr=np.array(dist['resistance']))
