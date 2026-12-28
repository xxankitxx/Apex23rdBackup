# The one result in favour of 7.D: did the rows of 1 point or more go their way more often than the place alone said? With range, and split into last trade / everything else
from lib23 import *
g = np.random.default_rng(23)
def tell(nm, p0, p1, y, d):
    q = 15 * np.clip(p1 - p0, -1, 1); m = np.abs(q) >= 1; w = np.sign(q) * (y - p0); U = np.unique(d)
    per = np.array([[w[m & (d == D)].sum(), (m & (d == D)).sum()] for D in U]); b = per[g.integers(0, len(U), (10000, len(U)))].sum(1); lo, hi = np.nanpercentile(b[:, 0] / b[:, 1] * 100, [2.5, 97.5])
    print("%-44s rows of 1 point or more: %4d of %d on %d days; went their way more than the basis said by %+.1f in 100 (%+.1f to %+.1f); the row itself promised %+.1f; error change %+.5f" % (nm, m.sum(), len(y), (per[:, 1] > 0).sum(), w[m].mean() * 100, lo, hi, np.abs(q[m]).mean() / 15 * 100, ((y - p0) ** 2 - (y - p1) ** 2).mean()))
Z = np.load(W / "c_out.npz")
a, d = Z["at_contact"], Z["at_contact_day"]; tell("at the touch, the document's two forecasts", a[:, 0], a[:, 1], a[:, 2], d)
b, e = Z["from_entry"], Z["from_entry_day"]; tell("from the purchase, the document's two", b[:, 0], b[:, 1], b[:, 2], e)
