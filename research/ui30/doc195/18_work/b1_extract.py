"""My own readings at the second of contact, from the one-second archive. No outcome is read here.
Per visit: the document's readings again (for checking), NIFTY now and 60 s before, when the level was made, arrival against usual.
Usage: b1_extract.py <seconds budget>; one small file a day."""
from lib18 import *
import calendar, gc
t0 = time.time(); budget = float(sys.argv[1]); t = load(); PX = R + 'research/books25dec/px/'
NAMES = ['distance', 'spread', 'queue', 'queue_change', 'speed', 'step', 'stretch', 'own', 'opposite', 'n_now', 'n_60', 'n_age_now', 'n_age_60', 'made', 'made_how', 'made_gap', 'toward10', 'usual10', 'pairs10', 'rms1', 'contact', 'purchase', 'mid', 'mid10_age']
def day_(day):
    z = np.load(PX + day + '.npz', allow_pickle=False); keys = {str(k): i for i, k in enumerate(z['keys'])}; a = z['a']; age = z['age']; base = int(z['base'])
    y, m, d = map(int, day.split('-')); assert base == calendar.timegm((y, m, d, 9, 0, 0)) - 19800
    sp = np.round(a[keys['NIFTY|SPOT'], :, 0].astype(float), 2); sa = age[keys['NIFTY|SPOT']]
    ix = np.flatnonzero(t['K_day'] == day); out = np.full((len(ix), len(NAMES)), np.nan); cache = {}
    for n, r in enumerate(ix):
        k = str(t['K_key'][r]); X = t['K_X'][r]; s = 1 if X[2] else -1; L = t['K_level'][r]; w = t['K_width'][r]; p = int(t['K_t'][r]) - base; c = p + int(t['K_con'][r])
        if k not in cache:
            q = np.round(a[keys[k]].astype(float), 2); l, b, bq, o, oq = q.T
            with np.errstate(invalid='ignore'): ok = (age[keys[k]] == 0) & (b > 0) & (o >= b) & (bq > 0) & (oq > 0) & (o <= b * 1.05)
            mid = np.where(ok, (b + o) / 2, np.nan)
            nb = len(l) // 60; lm = l[:nb * 60].reshape(nb, 60)
            with np.errstate(invalid='ignore'): hi = np.where(np.isnan(lm).all(1), np.nan, np.nanmax(np.where(np.isnan(lm), -1, lm), 1)); lo = np.where(np.isnan(lm).all(1), np.nan, np.nanmin(np.where(np.isnan(lm), 1e9, lm), 1))
            cache[k] = l, b, bq, o, oq, ok, mid, hi, lo
        l, b, bq, o, oq, ok, mid, hi, lo = cache[k]; F = dict.fromkeys(NAMES, np.nan); F['contact'], F['purchase'], F['mid'] = c, p, mid[c]
        # the document's readings: last 12 seconds up to and including the contact second
        W = np.flatnonzero(ok[c - 12:c + 1]) + c - 12; assert W[-1] == c
        F['distance'] = s * (mid[c] - L) / w; F['spread'] = (o[c] - b[c]) / w; im = lambda i: s * (bq[i] - oq[i]) / (bq[i] + oq[i])
        F['queue'] = im(c); F['queue_change'] = im(c) - im(W[0]); F['speed'] = s * (mid[c] - mid[W[0]]) / w * 10 / max(1, c - W[0]); F['step'] = s * (mid[c] - mid[W[-2]]) / w if len(W) > 1 else 0.
        F['stretch'] = s * (l[c] - mid[c]) / w if l[c] == l[c] else 0.; top, opp = (bq, oq) if s == 1 else (oq, bq)
        F['own'] = math.log(top[c] / max(1., np.median(top[W]))); F['opposite'] = math.log(opp[c] / max(1., np.median(opp[W])))
        # 1 NIFTY
        F['n_now'], F['n_60'], F['n_age_now'], F['n_age_60'] = sp[c], sp[c - 60], sa[c], sa[c - 60]
        # 2 when the level was made
        lab = str(t['K_label'][r])
        if lab.startswith('prior'): F['made'], F['made_how'], F['made_gap'] = 900 - 375 * 60, 0, 0
        elif lab.startswith('swing'):
            e = (hi if 'high' in lab else -lo); T = L if 'high' in lab else -L; m1 = p // 60 - 3        # last minute that can be known: (m+3)*60 <= p
            mm = np.arange(15, m1 + 1)
            if len(mm):
                g = np.abs(e[mm] - T); near = g <= w + 1e-9
                piv = np.array([j >= 17 and e[j] > e[j - 1] and e[j] > e[j - 2] and e[j] > e[j + 1] and e[j] > e[j + 2] for j in mm]) & near
                if piv.any(): j = np.flatnonzero(piv); j = j[g[j] <= g[j].min() + .025][-1]; F['made'], F['made_how'], F['made_gap'] = (mm[j] + 1) * 60, 1, g[j]
                elif near.any(): j = np.flatnonzero(g <= g[near].min() + .001)[-1]; F['made'], F['made_how'], F['made_gap'] = (mm[j] + 1) * 60, 2, g[j]
        else:
            lo_, hi_ = 900, (min(1800, p + 1) if lab.startswith('OR') else p + 1); g = np.abs(l[lo_:hi_] - L)
            if len(g) and np.isfinite(g).any():
                gm = np.nanmin(g)
                if gm <= w + 1e-9: F['made'], F['made_how'], F['made_gap'] = lo_ + int(np.flatnonzero(g <= gm + .001)[0]), 3, gm
        # 3 arrival against usual
        back = np.flatnonzero(ok[c - 13:c - 9]);
        if len(back): j = c - 13 + back[-1]; F['toward10'] = -s * (mid[c] - mid[j]) * 10 / (c - j); F['mid10_age'] = c - j
        h0 = max(910, c - 610); g = np.abs(mid[h0:c - 9] - mid[h0 - 10:c - 19]); g = g[np.isfinite(g)]; F['pairs10'] = len(g)
        if len(g) >= 60: F['usual10'] = np.median(g)
        st = np.diff(mid[c - 60:c + 1]); st = st[np.isfinite(st)]; F['rms1'] = np.sqrt(np.mean(st ** 2)) / w if len(st) else 0.
        out[n] = [F[k_] for k_ in NAMES]
    np.savez_compressed(H + f'feat/{day}.npz', row=ix, v=out); return len(ix)
days = sorted(set(map(str, t['K_day'])))
for d in days:
    if os.path.exists(H + f'feat/{d}.npz'): continue
    if time.time() - t0 > budget: print('budget used, next', d); break
    n = day_(d); gc.collect(); print(d, n, f'{time.time()-t0:.0f}s', flush=True)
print('done', len([f for f in os.listdir(H + 'feat') if f.endswith('.npz')]), 'of', len(days))
