"""The one look at December: place model + three additions against the place model. Taught on 22 days to 30 November."""
from lib18 import *
if os.path.exists(H + 'c2_result.npz'): print('already looked; see c2_december.log'); sys.exit()
t = load(); d = t['K_day']; tr = d < SPLIT; te = ~tr; X = t['K_X'][:, :6]; y = t['K_y']; A = np.load(H + 'add.npz')['A']; mu = np.nanmean(A[tr], 0); A = np.where(np.isnan(A), mu, A)
p0, _ = fit(X[tr], y[tr], X[te]); p1, b = fit(np.c_[X, A][tr], y[tr], np.c_[X, A][te]); g = (p0 - y[te]) ** 2 - (p1 - y[te]) ** 2; dd = byday(g, d[te]); s = boot(dd, 10000, 18)
print('December visits', te.sum(), 'days', len(dd), 'Brier place', round(((p0 - y[te]) ** 2).mean(), 6), 'with three', round(((p1 - y[te]) ** 2).mean(), 6))
print('gain per day', round(dd.mean() * 1e5, 1), 'e-5, range', np.round(np.quantile(s, [.025, .975]) * 1e5, 1), 'better on', (dd > 0).sum(), 'of 18; weights', np.round(b, 3))
print('YES' if np.quantile(s, .025) > 0 else 'NO: the range includes no gain')
np.savez(H + 'c2_result.npz', p0=p0, p1=p1, dd=dd)
