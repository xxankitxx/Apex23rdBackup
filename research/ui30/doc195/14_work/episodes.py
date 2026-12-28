"""For each start: bid and ask (in 5-paise ticks) from 66 s before to 280 s after, the usable flag, and the age of the nearest levels.
Usage: episodes.py <first day index> <last day index>"""
import sys
from lib import *
PRE, POST = 66, 281
s = pd.read_csv(H + 'starts.csv'); days = sorted(s.day.unique()); lo, hi = int(sys.argv[1]), int(sys.argv[2])
os.makedirs(H + 'ep', exist_ok=True)
def bars(last, okp):
    """one-minute high/low of the last traded price; index = minute since 09:00"""
    M = N // 60; hi_ = np.full(M, np.nan); lo_ = np.full(M, np.nan)
    L = np.where(okp, last, np.nan)[:M * 60].reshape(M, 60)
    any_ = np.isfinite(L).any(1)
    hi_[any_] = np.nanmax(L[any_], 1); lo_[any_] = np.nanmin(L[any_], 1)
    return hi_, lo_, any_
for day in days[lo:hi]:
    g = s[s.day == day]; keys, a, age, base = load(day); ix = {k: i for i, k in enumerate(keys)}
    n = len(g); B = np.zeros((n, PRE + POST), np.uint16); A_ = np.zeros_like(B); U = np.zeros((n, PRE + POST), bool); meta = []
    cache = {}
    for j, r in enumerate(g.itertuples()):
        i = ix[r.key]; sec = int(np.floor(r.t_in)) - base; x = a[i]
        if r.key not in cache:
            ok = usable(x, age[i]); okp = (age[i] == 0) & np.isfinite(x[:, 0]) & (x[:, 0] > 0)
            okp = okp & (np.arange(N) >= 900)                     # from 09:15
            cache[r.key] = (ok, okp) + bars(x[:, 0], okp)
        ok, okp, bh, bl, ba = cache[r.key]
        w0, w1 = sec - PRE, sec + POST; c0, c1 = max(w0, 0), min(w1, N)
        b = np.nan_to_num(x[c0:c1, 1]); q = np.nan_to_num(x[c0:c1, 3])
        B[j, c0 - w0:c1 - w0] = np.clip(np.round(b * 20), 0, 65535); A_[j, c0 - w0:c1 - w0] = np.clip(np.round(q * 20), 0, 65535)
        U[j, c0 - w0:c1 - w0] = ok[c0:c1]
        out = [r.day, r.key, r.book, r.row, r.t_in, sec, r.rr, r.expiry, r.px, r.sup, r.res]
        past = np.flatnonzero(okp[:sec + 1]); P = x[past, 0]
        for side, txt in (('S', r.sup), ('R', r.res)):
            L = levels(txt)
            if not L: out += ['', np.nan, np.nan, np.nan]; continue
            v = L[0][0]; labs = sorted({l for p, l in L if abs(p - v) < 1e-9})
            ext_age = np.nan; piv_known = np.nan; piv_age = np.nan
            for lab in labs:
                if lab in ('day high', 'day low') and len(P):
                    e = P.max() if lab == 'day high' else P.min()
                    h = np.flatnonzero(np.abs(P - v) < .026)
                    if len(h): ext_age = sec - past[h[0]] if np.isnan(ext_age) else min(ext_age, sec - past[h[0]])
                if lab in ('swing high', 'swing low'):
                    arr = bh if lab == 'swing high' else bl
                    m = np.flatnonzero(np.abs(arr[:sec // 60 + 1] - v) < .026)       # minutes whose extreme is this price
                    # the engine needs the bar, two before and two after; it knows it when the fifth bar is complete
                    best = np.nan; bage = np.nan
                    for c in m:
                        have = np.flatnonzero(ba[:N // 60]); p = np.searchsorted(have, c)
                        if p < 2 or p + 2 >= len(have): continue
                        nb = arr[have[[p - 2, p - 1, p + 1, p + 2]]]
                        good = (arr[c] > nb).all() if lab == 'swing high' else (arr[c] < nb).all()
                        if good:
                            known = (have[p + 2] + 1) * 60
                            if known <= sec + 1: best, bage = 1.0, sec - (c + 1) * 60
                            elif np.isnan(best): best, bage = 0.0, sec - (c + 1) * 60
                    piv_known, piv_age = best, bage
            out += ['+'.join(labs), ext_age, piv_known, piv_age]
        meta.append(out)
    cols = 'day key book row t_in sec rr expiry px sup res s_lab s_extage s_pknown s_page r_lab r_extage r_pknown r_page'.split()
    pd.DataFrame(meta, columns=cols).to_csv(H + f'ep/{day}.csv', index=False)
    np.savez_compressed(H + f'ep/{day}.npz', b=B, a=A_, u=np.packbits(U, axis=1))
    print(day, n, flush=True)
