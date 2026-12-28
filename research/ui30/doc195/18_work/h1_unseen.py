"""A check on six days the document never used (19 to 27 October: no recorded levels then). Every option of the archive, every 3 minutes 09:20 to 15:10, both sides,
line at an ordinary distance (drawn from the real visits). ONE question, fixed before looking: is the ruler on the average of quote middle and last trade better than on the middle alone?"""
from lib18 import *
import gc
S = dict(np.load(H + 'starts.npz')); PX = R + 'research/books25dec/px/'; used = set(map(str, S['day'])); t0 = time.time(); O = []; DD = []
for day in [f[:-4] for f in sorted(os.listdir(PX)) if f[:-4] not in used]:
    g = np.random.default_rng(int(day.replace('-', ''))); q = np.load(PX + day + '.npz', allow_pickle=False); keys = [str(k) for k in q['keys']]; a = q['a']; age = q['age']; m_ = 0
    for ki, k in enumerate(keys):
        if '|OPT|' not in k: continue
        l, b, bq, o, oq = np.round(a[ki].astype(float), 2).T
        with np.errstate(invalid='ignore'): ok = (age[ki] == 0) & (b > 0) & (o >= b) & (bq > 0) & (oq > 0) & (o <= b * 1.05)
        mid = np.where(ok, (b + o) / 2, np.nan); mv = np.abs(mid[5:] - mid[:-5]); mv = np.r_[np.full(5, np.nan), mv]
        for i in range(1200, 22200, 180):
            his = np.flatnonzero(ok[i - 60:i]) + i - 60
            if len(his) < 25 or i - his[-1] > 3 or his[0] > i - 50: continue
            v = mv[his]; v = v[np.isfinite(v)]
            if len(v) < 10: continue
            j = his[-1]; w = max(.10, o[j] - b[j], float(np.median(v))); aft = np.flatnonzero(ok[i + 1:i + 181]) + i + 1; hole = np.flatnonzero(np.diff(np.r_[i, aft]) > 5); stop = aft[hole[0]] if len(hole) else 10 ** 9
            for s, pool in ((1, S['ds']), (-1, S['dr'])):
                line = round((mid[j] - s * pool[g.integers(len(pool))] * w) * 20) / 20
                if line <= .05: continue
                x = s * (mid[aft] - line) / w; h = np.flatnonzero((x <= 1) & (aft < stop) & (aft <= i + 90))
                if not len(h): continue
                c = aft[h[0]]; sl = aft[(aft >= c) & (aft <= c + 90) & (aft < stop)]; B, A_ = (b, o) if s == 1 else (o, b)
                hd = s * (B[sl] - line) >= 2 * w; br = s * (A_[sl] - line) <= -2 * w; e = np.flatnonzero(hd | br)
                if not len(e) or e[0] == 0: continue
                st = np.diff(mid[c - 60:c + 1]); st = st[np.isfinite(st)]; O.append((hd[e[0]], s * (mid[c] - line) / w, (o[c] - b[c]) / w, s * (l[c] - mid[c]) / w, np.sqrt(np.mean(st ** 2)) / w)); DD.append(day)
    print(day, len(keys), len(O), f'{time.time()-t0:.0f}s', flush=True); del a, q; gc.collect()
np.savez_compressed(H + 'unseen.npz', v=np.array(O, float), d=np.array(DD))
y, z, u, last, rms = np.array(O, float).T; d = np.array(DD); P = {'document formula': .5 + z / (4 + u), 'average of middle and last': .5 + (z + last / 2) / (4 + u), 'step counted': .5 + z / (4 + u + 1.5 * rms), 'both': .5 + (z + last / 2) / (4 + u + 1.5 * rms)}
P = {k: np.clip(p, 0, 1) for k, p in P.items()}; L0 = (P['document formula'] - y) ** 2; print('contacts', len(y), 'days', len(set(DD)), 'held', round(y.mean(), 4), 'constant', round(y.var(), 5))
for k, p in P.items(): g = byday(L0 - (p - y) ** 2, d); print(f'  {k:28s} error {((p-y)**2).mean():.5f} says {p.mean():.4f} | gain by day', np.round(g * 1e5, 0), 'mean', round(g.mean() * 1e5, 0))
