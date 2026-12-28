"""Does the page's 'confidence: high / medium / low' (today's hit rate of 2-minute leans so far) say anything about the leans made under it?"""
import glob, os, numpy as np
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'origins'); A = {}
for f in sorted(glob.glob(O + '/2026-*.npz')):
    d = os.path.basename(f)[:10]; z = np.load(f); R, S = z['R'], z['S']; t, F, mu, sd = R[:, 0], R[:, 1], R[:, 3], R[:, 10]
    k = np.searchsorted(S[:, 0], t + 120.5) - 1; y = np.where(np.abs(S[k, 0] - t - 120) <= 2, S[k, 1], np.nan) - F
    lean = np.abs(mu / sd) >= .15; cnt = lean & (np.abs(y) >= .25 * sd); hit = np.sign(mu) == np.sign(y)
    for i in np.flatnonzero(lean & np.isfinite(y) & (y != 0)):
        done = cnt & (t + 120 <= t[i]); n = done.sum(); dn = n * 5 / 120
        w = 'untested' if dn < 10 else 'high' if hit[done].mean() >= .6 else 'medium' if hit[done].mean() >= .55 else 'low'
        A.setdefault(w, {}).setdefault(d, []).append(hit[i])
for w, v in A.items():
    m = {d: np.mean(x) for d, x in v.items()}; print(w, 'days', len(m), 'days at or under half', sum(x <= .5 for x in m.values()), 'right by day %.3f' % np.mean(list(m.values())), 'pooled %.3f' % np.mean(np.concatenate(list(v.values()))), 'n', sum(map(len, v.values())))
