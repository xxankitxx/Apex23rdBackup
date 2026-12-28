"""Is 'more numbers made it worse' solid or luck?  Looking back (hindsight): December is known here. E = from entry (12 extra), K = at contact (13 extra)."""
from lib18 import *
import math
t = load(); t0 = time.time(); r = np.random.default_rng(1812)
for tag, nb in (('E', 5), ('K', 6)):
    X, y, d = t[tag + '_X'], t[tag + '_y'], t[tag + '_day']; tr = d < SPLIT; te = ~tr; ytr, yte = y[tr], y[te]
    p0, _ = fit(X[tr][:, :nb], ytr, X[te][:, :nb]); p1, _ = fit(X[tr], ytr, X[te]); L0 = (p0 - yte) ** 2; g = L0 - (p1 - yte) ** 2; dd = byday(g, d[te]); n = len(dd); cnt = np.bincount(np.unique(d[te], return_inverse=True)[1])
    print(f'\n== {tag}: {X.shape[1]-nb} extra readings; gain per day {dd.mean():.5f}, all visits equal {g.mean():.5f}', flush=True)
    # 1 other ranges
    s = boot(dd, 100000, 1); se = dd.std(ddof=1) / n ** .5; tq = 2.10982
    k = (dd > 0).sum(); coin = sum(math.comb(n, i) for i in range(min(k, n - k) + 1)) / 2 ** n
    ix = r.integers(0, n, (100000, n)); w = np.bincount(np.unique(d[te], return_inverse=True)[1], g)          # by-visit weighting, whole days drawn
    sv = w[ix].sum(1) / cnt[ix].sum(1); fl = (np.abs((r.choice([-1, 1], (100000, n)) * dd).mean(1)) >= abs(dd.mean())).mean()
    print(' 1 range 100,000 draws', rng95(s), '| t-range', np.round([dd.mean() - tq * se, dd.mean() + tq * se], 5), '| visits equal', rng95(sv), '| sign flips: chance', round(fl, 3), '| coin gives', k, 'or fewer/more on one side:', round(coin, 3), 'both sides', round(min(1, 2 * coin), 3))
    lo = [np.quantile(boot(np.delete(dd, i), 10000, 5), [.025, .975]) for i in range(n)]; inc = [str(np.unique(d[te])[i]) for i in range(n) if (lo[i][0] < 0) == (lo[i][1] > 0)]
    print('   leaving out one day: range includes zero for', len(inc), 'of', n, 'days', inc)
    # 2 teaching days drawn again too
    ud = np.unique(d[tr]); ui = np.searchsorted(ud, d[tr]); G = []
    for _ in range(1000):
        c = np.bincount(r.integers(0, len(ud), len(ud)), minlength=len(ud)).astype(float); ww = c[ui]; m = ww > 0
        a0, _ = fit(np.repeat(X[tr][m][:, :nb], ww[m].astype(int), 0), np.repeat(ytr[m], ww[m].astype(int)), X[te][:, :nb]); a1, _ = fit(np.repeat(X[tr][m], ww[m].astype(int), 0), np.repeat(ytr[m], ww[m].astype(int)), X[te])
        q = byday((a0 - yte) ** 2 - (a1 - yte) ** 2, d[te]); G.append((q.mean(), q[r.integers(0, n, n)].mean()))
        if time.time() - t0 > 250: break
    G = np.array(G); print(' 2 teaching days drawn again,', len(G), 'times: middle', round(np.median(G[:, 0]), 5), rng95(G[:, 0]), 'worse in', round(100 * (G[:, 0] < 0).mean(), 1), '% | December days drawn too', rng95(G[:, 1]), 'worse in', round(100 * (G[:, 1] < 0).mean(), 1), '%', f'{time.time()-t0:.0f}s', flush=True)
    # 3 useless numbers: same readings handed to the wrong visits (all shifted by the same number of places, neighbours stay neighbours)
    U = []; ntr, nte = tr.sum(), te.sum()
    for _ in range(1000):
        E1, E2 = np.roll(X[tr][:, nb:], r.integers(60, ntr - 60), 0), np.roll(X[te][:, nb:], r.integers(60, nte - 60), 0)
        q, _ = fit(np.c_[X[tr][:, :nb], E1], ytr, np.c_[X[te][:, :nb], E2]); U.append(byday(L0 - (q - yte) ** 2, d[te]).mean())
        if time.time() - t0 > 500: break
    U = np.array(U); print(' 3 useless numbers,', len(U), 'times: middle', round(np.median(U), 5), '95 of 100 between', rng95(U), '| as bad as the real ones or worse in', round(100 * (U <= dd.mean()).mean(), 1), '%, as good or better in', round(100 * (U >= dd.mean()).mean(), 1), '%', f'{time.time()-t0:.0f}s', flush=True)
    np.savez(H + f'd1_{tag}.npz', dd=dd, G=G, U=U)
    # 4 other months
    pa, pb = np.zeros(len(y)), np.zeros(len(y))
    for u in np.unique(d): a = d != u; pa[~a], _ = fit(X[a][:, :nb], y[a], X[~a][:, :nb]); pb[~a], _ = fit(X[a], y[a], X[~a])
    q = byday((pa - y) ** 2 - (pb - y) ** 2, d); isD = np.unique(d) >= SPLIT
    print(' 4 all 40 days, one left out: gain', round(q.mean(), 5), rng95(boot(q)), 'better on', (q > 0).sum(), 'of 40 | the 22 early days', round(q[~isD].mean(), 5), rng95(boot(q[~isD])), (q[~isD] > 0).sum(), '| the 18 December days', round(q[isD].mean(), 5), rng95(boot(q[isD])), (q[isD] > 0).sum())
    a0, _ = fit(X[te][:, :nb], yte, X[tr][:, :nb]); a1, _ = fit(X[te], yte, X[tr]); q = byday((a0 - ytr) ** 2 - (a1 - ytr) ** 2, d[tr]); print('   taught on December, tested on October and November', round(q.mean(), 5), rng95(boot(q)), 'better on', (q > 0).sum(), 'of 22')
    c0 = byday((ytr.mean() - yte) ** 2 - L0, d[te]); c1 = byday((ytr.mean() - yte) ** 2 - (p1 - yte) ** 2, d[te]); print('   against the constant: place', round(c0.mean(), 5), rng95(boot(c0)), (c0 > 0).sum(), '| expanded', round(c1.mean(), 5), rng95(boot(c1)), (c1 > 0).sum())
    # 5 stronger brake on the extra readings only
    out = []
    for lam in (10, 30, 100, 300, 1000, 3000, 10000, 1e6):
        p, _ = fit(X[tr], ytr, X[te], np.r_[np.full(nb, 10.), np.full(X.shape[1] - nb, lam)]); out.append((lam, round(byday(L0 - (p - yte) ** 2, d[te]).mean() * 1e5, 1)))
    print(' 5 brake on the extras: gain in 0.00001', out, f'{time.time()-t0:.0f}s', flush=True)
