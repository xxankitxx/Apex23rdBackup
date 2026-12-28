"""Level visits from the document's DESCRIPTION. Reads the small extract ep/. One row per start and side."""
from lib import *
PRE, POST = 66, 281

def read_ep():
    M, B, A, U = [], [], [], []
    for f in sorted(os.listdir(H + 'ep')):
        if not f.endswith('.csv'): continue
        m = pd.read_csv(H + 'ep/' + f); z = np.load(H + 'ep/' + f[:-4] + '.npz')
        M.append(m); B.append(z['b']); A.append(z['a']); U.append(np.unpackbits(z['u'], axis=1)[:, :PRE + POST].astype(bool))
    return pd.concat(M, ignore_index=True), np.concatenate(B) / 20.0, np.concatenate(A) / 20.0, np.concatenate(U)

def scale(b, a, u):
    """last usable quote before the purchase second, width parts"""
    w = np.flatnonzero(u[6:PRE]) + 6                         # the 60 seconds before
    if len(w) < 20: return None
    mid = (b + a) / 2; j = w[-1]
    if PRE - j > 5: return None
    prev = np.searchsorted(w, w - 5, side='right') - 1        # last usable second at least 5 s earlier
    ok = prev >= 0
    ch = np.abs(mid[w[ok]] - mid[w[prev[ok]]])
    return mid[j], a[j] - b[j], float(np.median(ch)) if len(ch) else 0.0, len(w)

def visit(b, a, u, level, sgn, w, zone=1.0, res=2.0, t_arr=90, t_after=90, gap=5, first=1):
    """outcome, contact offset (s after the purchase second), resolution offset after contact"""
    last = np.flatnonzero(u[:PRE + first])[-1]; mid = (b + a) / 2
    c = None
    for i in range(PRE + first, PRE + t_arr + 1):
        if not u[i]: continue
        if i - last > gap: return 'censored', None, None
        last = i
        if sgn * (mid[i] - level) / w <= zone: c = i; break
    if c is None:
        return ('censored' if PRE + t_arr - last > gap else 'untouched'), None, None
    up, dn = level + res * w, level - res * w
    for i in range(c, c + t_after + 1):
        if not u[i]: continue
        if i - last > gap: return 'censored', c - PRE, None
        last = i
        if sgn > 0: h, k = b[i] >= up - 1e-9, a[i] <= dn + 1e-9
        else: h, k = a[i] <= dn + 1e-9, b[i] >= up - 1e-9
        if h: return 'held', c - PRE, i - c
        if k: return 'broke', c - PRE, i - c
    return ('censored' if c + t_after - last > gap else 'unresolved'), c - PRE, None

def table(zone=1.0, res=2.0, t_after=90, min_start=1.5, first=1):
    m, B, A, U = read_ep(); out = []; drop = dict(minute=0, disc=0, close=0, missing=0, starts=0)
    for n, r in enumerate(m.itertuples()):
        b, a, u = B[n], A[n], U[n]; q = scale(b, a, u)
        if q is None: drop['minute'] += 1; continue
        m0, sp0, mv, nq = q
        if abs(m0 / r.px - 1) > .03: drop['disc'] += 1; continue
        drop['starts'] += 1; w = max(.10, sp0, mv)
        for side, sgn, txt, lab, ext, pk, page in (('support', 1, r.sup, r.s_lab, r.s_extage, r.s_pknown, r.s_page),
                                                   ('resistance', -1, r.res, r.r_lab, r.r_extage, r.r_pknown, r.r_page)):
            L = levels(txt)
            if not L: drop['missing'] += 1; continue
            lv = L[0][0]; x0 = sgn * (m0 - lv) / w
            if x0 < min_start - 1e-9: drop['close'] += 1; continue
            o, c, k = visit(b, a, u, lv, sgn, w, zone, res, 90, t_after, 5, first)
            xc = uc = np.nan
            if c is not None:
                i = PRE + c; xc = sgn * ((b[i] + a[i]) / 2 - lv) / w; uc = (a[i] - b[i]) / w
            out.append((n, r.day, r.key, r.t_in, r.sec, r.rr, int(r.expiry == r.day), side, lab, ext, pk, page, lv, m0, sp0, mv, w, x0, o, c, k, xc, uc))
    e = pd.DataFrame(out, columns='ep day key t_in sec rr expday side label ext_age piv_known piv_age level m0 sp0 mv5 w x0 outcome contact_s res_s xc uc'.split())
    return e, drop

if __name__ == '__main__':
    e, drop = table(); e.to_csv(H + 'events_base.csv', index=False)
    print(drop); print('observations', len(e)); print(e.outcome.value_counts().to_dict())
    r = e[e.outcome.isin(['held', 'broke'])]
    print('through at first contact', int((r.res_s == 0).sum()), r[r.res_s == 0].outcome.value_counts().to_dict())
    print(r.groupby('side').outcome.value_counts().unstack()); 
