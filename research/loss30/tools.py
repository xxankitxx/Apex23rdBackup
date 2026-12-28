"""Shared tools. In your script:
    import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L        # also gives L.Q (bench30) and L.B (books25dec bench)
    F=L.facts()                 # every trade of every book, 46 sessions, column period = last30 / early16 (columns: see BRIEF.md)
    L.acct(['apex_edge','spot_orb45'], days=L.L30)      # ONE all-in account: takes any signal of these books while free, first name wins a tie in the same second
    L.acct([...], days, start='day'|'grow', pick=f)     # pick(trade_row_dict, history_list)->bool refuses or accepts, using only the past
    L.show(result)              # losing days and trades first, money, best-day dependence
    L.luck(result_days_a, result_days_b)                # day-resampled 90 % range of the difference
Book 'orb_right' = spot_orb45 rebuilt with the RIGHT opening range (checker 17 of docs/192). Use it, not spot_orb45, for anything about the future.
Results are after spread and charges (`cost`)."""
import sys, time, calendar, functools, pickle, numpy as np, pandas as pd
sys.path[:0] = ['D:/ApexOptions/research/shadow30', 'D:/ApexOptions/research/books25dec']
import bench30 as Q, bench as B
L30, E16, ALL = Q.L30, Q.E16, Q.DAYS
@functools.lru_cache(1)
def facts(): return pd.read_pickle('D:/ApexOptions/research/loss30/facts.pkl')
@functools.lru_cache(1)
def _legs():
    F = facts(); base = F.day.map(lambda d: calendar.timegm(time.strptime(d, '%Y-%m-%d'))) - 19800 + 9 * 3600; F = F.assign(a=(F.t_in - base).astype(int), z=(F.t_out - base).astype(int)); G = {}
    for r in F.sort_values('t_in').to_dict('records'): G.setdefault((r['book'], r['day']), []).append(r)
    for r in pickle.load(open('D:/ApexOptions/research/loss30/orb_right.pkl', 'rb')): G.setdefault(('orb_right', r['day']), []).append(r)
    return G
def legs(book, day): return _legs().get((book, day), [])
def acct(pool, days=None, pick=None, start='day'):
    days = L30 if days is None else days; T = []; D = {}; hist = []
    for d in days:
        S = sorted(((r['a'], n, r) for n, b in enumerate(pool) for r in legs(b, d)), key=lambda x: x[:2]); free = -1; m = 1.0
        for a, n, r in S:
            if a < free or (pick and not pick(r, hist)): continue
            T.append(r); hist.append(r); free = r['z']; m *= 1 + r['cost'] / 100
        D[d] = (m - 1) * 100
    return dict(pool=list(pool), trades=T, days=pd.Series(D), start=start)
def show(R):
    c = np.array([t['cost'] for t in R['trades']]); d = R['days']; tr = {t['day'] for t in R['trades']}; g = d.values; r = np.random.default_rng(1); q = [g[r.integers(0, len(g), len(g))].mean() for _ in range(2000)] if len(g) else [0]
    if not len(c): return dict(pool=R['pool'], trades=0)
    return dict(pool='>'.join(R['pool'])[:90], days=len(d), losing_days=int(sum(d[x] <= 0 for x in tr)), no_trade_days=len(d) - len(tr), trades=len(c), lost=int((c <= 0).sum()), avg_trade=round(c.mean(), 2), avg_day=round(g.mean(), 2), day_range90=(round(np.percentile(q, 5), 1), round(np.percentile(q, 95), 1)), mid_day=round(np.median(g), 1), worst_day=round(g.min(), 1),
        without_best3=round(np.sort(g)[:-3].mean(), 2) if len(g) > 3 else None, rs_fresh_lakh_each_day=int(g.sum() * 1000), lakh_growing=round(float(np.prod(1 + g / 100)), 2))
def luck(a, b, n=4000):
    z = (a - b).fillna(0).values; r = np.random.default_rng(2); m = z[r.integers(0, len(z), (n, len(z)))].mean(1); return dict(gain=round(z.mean(), 2), range90=(round(np.percentile(m, 5), 2), round(np.percentile(m, 95), 2)), without_best=round((z.sum() - z.max()) / max(1, len(z) - 1), 2))
