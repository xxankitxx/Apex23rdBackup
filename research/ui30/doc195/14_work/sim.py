"""Real outcome, mirrored outcome and a price without direction, for one definition.
Usage: sim.py <name> <zone> <result> <seconds after contact> [paths]  ->  res_<name>.csv (contacts only)
  o     real outcome                       mir   real path turned upside down around the contact price, same spread, same holes
  nh nb share of made-up paths held/broke, steps from the 59 s before the contact, random sign, whole spread needed
  ah ab the same with the steps of the 60 s after the contact
  f     formula 0.5 + x/(2*result+spread)"""
import sys, time
from lib import *
name, zone, res, T = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]); K = int(sys.argv[5]) if len(sys.argv) > 5 else 1000
t0 = time.time(); rng = np.random.default_rng(195)
e = pd.read_csv(H + f'visits_{zone}.csv'); z = np.load(H + f'quotes_{zone}.npz'); b, a, u = z['b'] / 20.0, z['a'] / 20.0, z['u']
c = e[e.state == 'contact'].copy(); assert (c.q.values == np.arange(len(b))).all()
n = len(c); O = 61; sg = np.where(c.side == 'support', 1, -1)[:, None]; w = c.w.values[:, None]; lv = c.level.values[:, None]
ix = np.maximum.accumulate(np.where(u, np.arange(u.shape[1]), -1), axis=1); ix0 = np.maximum(ix, 0); R = np.arange(n)[:, None]
mid = (b + a) / 2; cm = mid[R, ix0]; cm[ix < 0] = np.nan                     # last usable middle price

def outcome(bb, aa):
    us = u[:, O:O + T + 1]; bb, aa = bb[:, O:O + T + 1], aa[:, O:O + T + 1]
    up, dn = lv + res * w - 1e-9, lv - res * w + 1e-9
    fav = np.where(sg > 0, bb >= up, aa <= dn) & us; bad = np.where(sg > 0, aa <= dn, bb >= up) & us
    k = np.arange(T + 1); last = np.maximum.accumulate(np.where(us, k, -1), axis=1); gap = np.zeros_like(us)
    gap[:, 1:] = us[:, 1:] & ((k[1:] - last[:, :-1]) > 5); blind = np.maximum.accumulate(gap, axis=1)
    hit = (fav | bad) & ~blind; f = hit.argmax(1); r = np.arange(n); any_ = hit[r, f]
    out = np.where(any_, np.where(fav[r, f], 'held', 'broke'), np.where(blind.any(1) | (T - last[:, -1] > 5), 'censored', 'unresolved'))
    return out, np.where(any_, f, -1)
c['o'], c['rs'] = outcome(b, a)
mc = mid[:, O][:, None]; half = (a - b) / 2; mm = 2 * mc - mid; c['mir'], c['mrs'] = outcome(mm - half, mm + half)
print(name, 'contacts', n, 'real', pd.Series(c.o).value_counts().to_dict(), 'mirror', pd.Series(c.mir).value_counts().to_dict(), f'{time.time()-t0:.0f}s', flush=True)

lim = (res + c.uc.values / 2 - 1e-6).astype(np.float32)
def walk(steps):
    """steps[contact, 59 or 60] in widths"""
    P = np.nan_to_num(steps).astype(np.float32); L = P.shape[1]; h = np.zeros(n); k = np.zeros(n); Tsum = 0.0
    for part in np.array_split(np.arange(n), 6):
        ci = np.repeat(part, K).astype(np.int32); x = c.xc.values.astype(np.float32)[ci]
        for t in range(T + 1):
            if t:
                j = rng.integers(0, 2 * L, len(ci), dtype=np.int16); s = P[ci, j % L]; x += np.where(j < L, s, -s)
            hu = x >= lim[ci]; hd = x <= -lim[ci]
            if hu.any(): h += np.bincount(ci[hu], minlength=n)
            if hd.any(): k += np.bincount(ci[hd], minlength=n)
            keep = ~(hu | hd); ci, x = ci[keep], x[keep]
            if not len(ci): break
    return h / K, k / K
d = np.diff(cm, axis=1) / w                                                  # d[:, i] = change into second i+1 (columns; contact is column 61)
c['nh'], c['nb'] = walk(d[:, O - 60:O - 1]); print('before-steps', f'{time.time()-t0:.0f}s', flush=True)
c['ah'], c['ab'] = walk(d[:, O:O + 60])
c['f'] = np.clip(.5 + c.xc / (2 * res + c.uc), 0, 1)
c.round(5).to_csv(H + f'res_{name}.csv', index=False); q = c[c.o.isin(['held', 'broke'])]
print('resolved', len(q), 'held', round(100 * (q.o == 'held').mean(), 2), '| no direction: main', round(100 * q.nh.sum() / (q.nh + q.nb).sum(), 2), 'after', round(100 * q.ah.sum() / (q.ah + q.ab).sum(), 2),
      'formula', round(100 * q.f.mean(), 2), 'mirror', round(100 * (q.mir == 'held').sum() / q.mir.isin(['held', 'broke']).sum(), 2), '| mean x', round(q.xc.mean(), 3), 'spread', round(q.uc.mean(), 3), f'{time.time()-t0:.0f}s')
