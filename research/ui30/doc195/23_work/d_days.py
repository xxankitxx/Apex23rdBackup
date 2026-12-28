# Part D: how many trading days until such a score could be shown to add anything
from lib23 import *
from scipy import stats
sys.argv = ["x"]
exec(open(W / "c_points.py", encoding="utf-8").read().split("save = {}")[0].split("# 1. bound")[0])          # lib + random
src = open(W / "c_points.py", encoding="utf-8").read(); exec(src[src.index("def ridge"):src.index("save = {}")])
J = list(read(DOCS / "195J_DECEMBER_VALIDATION_25DEC.csv"))
def days_(day, gain): return np.array([gain[day == D].mean() for D in np.unique(day)]), np.array([(day == D).sum() for D in np.unique(day)])
def need(mean, sd, pw=.8):
    if mean <= 0: return float("inf")
    n = 3
    while n < 1e6:       # with the small-sample correction
        nc = mean / sd * math.sqrt(n); tc = stats.t.ppf(.975, n - 1)
        if 1 - stats.nct.cdf(tc, n - 1, nc) >= pw: return n
        n = n + 1 if n < 400 else int(n * 1.02) + 1
    return float("inf")
Z = {}
def row(name, day, gain):
    v, n = days_(day, gain); m, lo, hi = day_range(v); sd = v.std(ddof=1); iid = gain.std(ddof=1) / math.sqrt(n.mean())
    print("%-52s %5d cases, %3.0f a day | gain %+.5f (%+.5f to %+.5f) | better on %2d of %d days | day-to-day spread %.5f (%.1f x that of unrelated cases) | days for 8 in 10: %s, half the gain: %s, 9 in 10: %s; upper end: %s" %
          (name, len(gain), n.mean(), m, lo, hi, (v > 0).sum(), len(v), sd, sd / iid, need(m, sd), need(m / 2, sd), need(m, sd, .9), need(hi, sd)))
    Z[name] = (v, sd, m, lo, hi, n)
ja = [r for r in J if r["approach_geometry"] != ""]; y = np.array([r["outcome"] != "untouched" for r in ja]) * 1.; dj = np.array([r["session"] for r in ja])
row("reached (195J)", dj, (y - fl(ja, "approach_geometry")) ** 2 - (y - fl(ja, "approach_expanded")) ** 2)
jd = [r for r in J if r["defence_geometry"] != ""]; y = np.array([r["outcome"] == "held" for r in jd]) * 1.; dj = np.array([r["session"] for r in jd])
row("held, said at the purchase (195J)", dj, (y - fl(jd, "defence_geometry")) ** 2 - (y - fl(jd, "defence_expanded")) ** 2)
k = [r for r in K if r["location"] != ""]; y = np.array([r["outcome"] == "held" for r in k]) * 1.; dk = np.array([r["session"] for r in k])
row("held, said at the touch (195K)", dk, (y - fl(k, "location")) ** 2 - (y - fl(k, "expanded")) ** 2)
# what in it is about the level? place + last trade = a better ruler; then the rest; then only the facts about the level
day = np.array([r["session"] for r in K]); Y = np.array([r["outcome"] == "held" for r in K]) * 1.; tr = day < "2026-12-01"; te = ~tr
st = evid[:, [5]]; kind = evid[:, 10:13]; rest = np.delete(evid, 5, 1)
f = lambda X: ridge(X[tr], Y[tr], X[te]); err = lambda p: (Y[te] - p) ** 2
p0, p1, p2, p3 = f(place), f(np.c_[place, st]), f(np.c_[place, st, rest]), f(np.c_[place, st, kind])
row("  of this: last trade against the middle (ruler)", day[te], err(p0) - err(p1))
row("  of this: the other twelve readings", day[te], err(p1) - err(p2))
row("  of this: kind of level only", day[te], err(p1) - err(p3))
# checked by drawing whole days again
v, sd, m, lo, hi, n = Z["held, said at the touch (195K)"]; g = np.random.default_rng(23)
def found(v, n, reps=20000):
    x = v[g.integers(0, len(v), (reps, n))]; t = x.mean(1) / (x.std(1, ddof=1) / math.sqrt(n)); return (t > stats.t.ppf(.975, n - 1)).mean()
print("\ndrawing December days again, held at the touch, gain as measured: " + ", ".join("%d days %.0f in 100" % (q, found(v, q) * 100) for q in (18, 40, 64, 90, 130)))
print("half the gain: " + ", ".join("%d days %.0f in 100" % (q, found(v - m / 2, q) * 100) for q in (64, 130, 250, 260)))
# looking every night at a worthless score
x = (v - m)[g.integers(0, len(v), (20000, 250))]; c = np.cumsum(x, 1); c2 = np.cumsum(x ** 2, 1); nn = np.arange(1, 251); s_ = np.sqrt((c2 - c ** 2 / nn) / np.maximum(nn - 1, 1)); t = c / nn / (s_ / np.sqrt(nn)); tc = stats.t.ppf(.975, np.maximum(nn - 1, 1))
for q in (64, 125, 250): print("worthless score, judged every night from day 10 to day %d: passes at least once in %.0f of 100; judged once at the end: %.1f" % (q, (t[:, 9:q] > tc[9:q]).any(1).mean() * 100, (t[:, q - 1] > tc[q - 1]).mean() * 100))
# by rule of thumb: cases needed = 7.85 x 4 x p(1-p) / gain
for gain in (m, m / 2, max(Z["  of this: the other twelve readings"][4], 0)):
    if gain > 0: print("gain %.5f = the forecast moves by %.1f points in the right direction; %d separate cases needed" % (gain, math.sqrt(gain) * 100, 7.85 / gain))
np.savez(W / "d_out.npz", contact=v)
