"""D. A made-up reading of known strength is planted into the real visits (real outcomes, real crowding of visits). How strong must it be to be found 8 times in 10?
reading = a real reading handed to the wrong visits (so it keeps its crowding) + strength x outcome. 'Found' = the 95 % range of the December gain stays above zero."""
from lib18 import *
t = load(); r = np.random.default_rng(99); t0 = time.time(); A = np.load(H + 'add.npz')['A']; NREP = int(sys.argv[1]) if len(sys.argv) > 1 else 200
trK = t['K_day'] < SPLIT; A = np.where(np.isnan(A), np.nanmean(A[trK], 0), A); A = (A - A[trK].mean(0)) / A[trK].std(0)
def run(name, X, y, d, nb, noise, nuse):
    tr = d < SPLIT; te = ~tr; ntr, nte = tr.sum(), te.sum(); B = X[:, :nb]; p0, _ = fit(B[tr], y[tr], B[te]); L0 = (p0 - y[te]) ** 2; u, di = np.unique(d[te], return_inverse=True); cnt = np.bincount(di)
    def rolled(M): o = np.empty_like(M); o[tr] = np.roll(M[tr], r.integers(60, ntr - 60), 0); o[te] = np.roll(M[te], r.integers(60, nte - 60), 0); return o
    print(f'{name}: 1 planted + {nuse-1} useless', flush=True); out = []
    for b in (0, .05, .1, .15, .2, .25, .3, .4):
        hit = up = 0; sp = []; ga = []
        for _ in range(NREP):
            Z = rolled(noise)[:, :nuse].copy(); e = rolled(A[:len(y), [0]] if len(A) == len(y) else noise[:, [0]])[:, 0]; Z[:, 0] = (e - e.mean()) / e.std() + b * y
            M = np.c_[B, Z]; p, _ = fit(M[tr], y[tr], M[te]); g = np.bincount(di, L0 - (p - y[te]) ** 2) / cnt; s = g[r.integers(0, len(g), (1000, len(g)))].mean(1); hit += np.quantile(s, .025) > 0; ga.append(g.mean())
            zt = Z[te, 0]; q = np.argsort(zt, kind='stable'); k = nte // 4; yy = y[te]; sp.append(yy[q[-k:]].mean() - yy[q[:k]].mean())
        out.append((b, 100 * hit / NREP, 100 * np.mean(sp), 1e5 * np.mean(ga))); print(f'   strength {b:.2f}: found {out[-1][1]:5.1f} of 100 | best minus worst quarter {out[-1][2]:5.1f} points | gain {out[-1][3]:7.1f}e-5', f'{time.time()-t0:.0f}s', flush=True)
    o = np.array(out); i = np.flatnonzero(o[:, 1] >= 80)
    if len(i) and i[0]: j = i[0]; f = (80 - o[j - 1, 1]) / (o[j, 1] - o[j - 1, 1]); print('   -> 8 in 10 at strength', round(o[j - 1, 0] + f * (o[j, 0] - o[j - 1, 0]), 3), '= best minus worst quarter', round(o[j - 1, 2] + f * (o[j, 2] - o[j - 1, 2]), 1), 'points')
run('MY TEST at contact (3 additions)', t['K_X'], t['K_y'], t['K_day'], 6, A, 3)
run("DOCUMENT'S TEST at contact (13 extras)", t['K_X'], t['K_y'], t['K_day'], 6, t['K_X'][:, 6:], 13)
run("DOCUMENT'S TEST from entry (12 extras)", t['E_X'], t['E_y'], t['E_day'], 5, t['E_X'][:, 5:], 12)
