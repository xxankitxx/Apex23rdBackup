"""Visits for one zone width, with the second-by-second quotes from 61 s before to 181 s after the contact.
Usage: contacts.py <zone> <smallest start distance>   ->  visits_<zone>.csv, quotes_<zone>.npz"""
import sys, time
from lib import *
import events as E
zone, ms = float(sys.argv[1]), float(sys.argv[2]); t0 = time.time(); PRE = E.PRE
m, B, A, U = E.read_ep(); print('read', f'{time.time()-t0:.0f}s', flush=True)
rows = []; q0 = []; drop = dict(minute=0, disc=0, close=0, missing=0, starts=0); W = np.arange(-61, 182)
for n, r in enumerate(m.itertuples()):
    b, a, u = B[n], A[n], U[n]; q = E.scale(b, a, u)
    if q is None: drop['minute'] += 1; continue
    m0, sp0, mv, nq = q
    if abs(m0 / r.px - 1) > .03: drop['disc'] += 1; continue
    drop['starts'] += 1; w = max(.10, sp0, mv); mid = (a + b) / 2; us = np.flatnonzero(u[PRE + 1:PRE + 91]) + PRE + 1
    prev = np.r_[np.flatnonzero(u[:PRE + 1])[-1], us]; hole = np.flatnonzero(np.diff(prev) > 5)
    stop = us[hole[0]] if len(hole) else 10 ** 6                       # from here on nothing is trusted
    for side, sgn, txt, lab, ext, pk, page in (('support', 1, r.sup, r.s_lab, r.s_extage, r.s_pknown, r.s_page), ('resistance', -1, r.res, r.r_lab, r.r_extage, r.r_pknown, r.r_page)):
        L = levels(txt)
        if not L: drop['missing'] += 1; continue
        lv = L[0][0]; x0 = sgn * (m0 - lv) / w
        if x0 < ms - 1e-9: drop['close'] += 1; continue
        x = sgn * (mid[us] - lv) / w; h = np.flatnonzero((x <= zone + 1e-9) & (us < stop))
        base = [n, r.day, r.key, r.t_in, r.sec, r.rr, int(r.expiry == r.day), side, lab, ext, pk, page, lv, m0, sp0, mv, w, x0]
        if not len(h):
            cens = stop < 10 ** 6 or PRE + 90 - prev[-1] > 5
            rows.append(base + ['censored' if cens else 'untouched', np.nan, np.nan, np.nan, -1]); continue
        c = us[h[0]]; k = c + W; k2 = np.clip(k, 0, len(u) - 1); inside = (k >= 0) & (k < len(u))
        rows.append(base + ['contact', c - PRE, sgn * (mid[c] - lv) / w, (a[c] - b[c]) / w, len(q0)])
        q0.append((np.round(b[k2] * 20).astype(np.uint16), np.round(a[k2] * 20).astype(np.uint16), u[k2] & inside))
e = pd.DataFrame(rows, columns='ep day key t_in sec rr expday side label ext_age piv_known piv_age level m0 sp0 mv5 w x0 state contact_s xc uc q'.split())
e.to_csv(H + f'visits_{zone:g}.csv', index=False)
np.savez_compressed(H + f'quotes_{zone:g}.npz', b=np.array([x[0] for x in q0]), a=np.array([x[1] for x in q0]), u=np.array([x[2] for x in q0]))
print(drop, len(e), e.state.value_counts().to_dict(), f'{time.time()-t0:.0f}s')
