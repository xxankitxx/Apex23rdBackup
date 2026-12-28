"""Was each named level true and already known at the purchase? From the one-second last traded prices. No outcomes.
Usage: verify.py <first day> <last day>"""
import sys
from lib import *
v = pd.read_csv(H + 'visits_1.csv'); days = sorted(v.day.unique()); lo, hi = int(sys.argv[1]), int(sys.argv[2]); out = []
def bars(x, ok):
    M = N // 60; L = np.where(ok, x, np.nan).reshape(M, 60); an = np.isfinite(L).any(1); h = np.full(M, np.nan); l = h.copy()
    h[an] = np.nanmax(L[an], 1); l[an] = np.nanmin(L[an], 1); return h, l, np.flatnonzero(an)
for day in days[lo:hi]:
    g = v[v.day == day]; keys, a, age, base = load(day); ix = {k: i for i, k in enumerate(keys)}; C = {}
    for r in g.itertuples():
        if r.key not in C:
            x = a[ix[r.key]][:, 0].astype(float); ok = (age[ix[r.key]] == 0) & np.isfinite(x) & (x > 0) & (np.arange(N) >= 900)
            h, l, have = bars(x, ok); ph, pl = [], []
            for p in range(2, len(have) - 2):
                nb = have[[p - 2, p - 1, p + 1, p + 2]]; c = have[p]; known = (have[p + 2] + 1) * 60
                if (h[c] > h[nb]).all(): ph.append((h[c], known, (c + 1) * 60))
                if (l[c] < l[nb]).all(): pl.append((l[c], known, (c + 1) * 60))
            C[r.key] = (x, ok, np.array(ph).reshape(-1, 3), np.array(pl).reshape(-1, 3))
        x, ok, ph, pl = C[r.key]; lab = r.label; sec = r.sec; res = dict(sw_diff=np.nan, sw_known_age=np.nan, sw_later_diff=np.nan, day_off=np.nan, or_off=np.nan, traded=np.nan)
        past = x[:sec + 1][ok[:sec + 1]]
        if len(past): res['traded'] = np.abs(past - r.level).min()
        if 'swing' in lab:
            P = np.concatenate([ph if 'swing high' in lab else ph[:0], pl if 'swing low' in lab else pl[:0]])
            if len(P):
                k = P[:, 1] <= sec + 1; d = np.abs(P[:, 0] - r.level)
                if k.any():
                    j = np.flatnonzero(k)[d[k].argmin()]; same = np.flatnonzero(k & (d <= d[j] + 1e-9)); res['sw_diff'] = d[j]; res['sw_known_age'] = sec - P[same, 1].max()
                if (~k).any(): res['sw_later_diff'] = d[~k].min()
        if len(past):
            if 'day high' in lab: res['day_off'] = past.max() - r.level
            if 'day low' in lab: res['day_off'] = r.level - past.min()
            o = x[900:min(1800, sec + 1)][ok[900:min(1800, sec + 1)]]
            if len(o):
                if 'OR high' in lab: res['or_off'] = o.max() - r.level
                if 'OR low' in lab: res['or_off'] = r.level - o.min()
        out.append(dict(i=r.Index, **res))
pd.DataFrame(out).to_csv(H + f'verify_{lo}.csv', index=False); print('done', lo, hi, len(out))
