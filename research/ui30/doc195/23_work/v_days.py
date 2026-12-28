# test of the days helper in lib23.py (need, smallest)
from lib23 import *
# the days helper
v = np.load(W / "d_out.npz")["contact"]; m, sd = v.mean(), v.std(ddof=1); print("exact daily gain %.6f, spread %.6f -> %d days (rounded inputs give %d)" % (m, sd, need(m, sd), need(.00169, .00482))); assert need(m, sd) == 67
assert need(0, 1) == float("inf") and need(-1, 1) == float("inf")
from scipy import stats
g = np.random.default_rng(3); k = 67; x = g.normal(.00169, .00482, (40000, k)); t = x.mean(1) / (x.std(1, ddof=1) / math.sqrt(k)); f = (np.abs(t) > stats.t.ppf(.975, k - 1)).mean(); print("67 made-up days with that gain: found in %.1f of 100" % (f * 100)); assert .78 < f < .82
assert abs(smallest(.00482, 67) / .00169 - 1) < .02; print("days helper: all checks pass")
