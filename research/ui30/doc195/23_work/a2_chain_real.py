# Part A continued, on the real visits: (1) breaks that come back, holds that fail afterwards; (2) the present place put into every later step
from lib23 import *
con = [np.load(W / f"x_con_{a:02d}.npz") for a in (0, 12, 30)]
w = np.concatenate([c["w"] for c in con]); B = np.load(W / "b_out.npz")
E = list(read(DOCS / "195E_FROZEN_OPTION_LEVEL_CONTACTS_25DEC.csv")); R = [E[i] for i in B["ids"]]
day = np.array([r["session"] for r in R]); out = np.array([r["outcome"] for r in R])
sgn = np.array([1 if r["side"] == "support" else -1 for r in R]); lev = np.array([float(r["level"]) for r in R]); wid = np.array([float(r["width"]) for r in R])
bid, ask, ok = w[:, :, 1].astype(float), w[:, :, 3].astype(float), w[:, :, 5] == 1
z, u, s = B["z"], B["u"], B["s"]
# nearer and farther side of the quote, in widths, seen from the side the price came from
near = np.where(sgn[:, None] == 1, bid - lev[:, None], lev[:, None] - ask) / wid[:, None]   # must be >= +2 for a hold
far = np.where(sgn[:, None] == 1, ask - lev[:, None], lev[:, None] - bid) / wid[:, None]    # must be <= -2 for a break
eps = 1e-6
stat = {}
rows = []
for i in range(len(R)):
    if out[i] not in ("held", "broke"): continue
    k = 60 + int(float(R[i]["resolution_s"]))
    T = np.flatnonzero(ok[i]); T = T[(T > k) & (T <= k + 90)]
    if not len(T) or T[0] - k > 5 or np.diff(np.r_[k, T]).max() > 5: rows.append((i, -1, -1)); continue
    full = T[-1] >= k + 86
    back = near[i, T] >= 2 - eps if out[i] == "broke" else far[i, T] <= -2 + eps
    line_ = (near[i, T] > 0) if out[i] == "broke" else (far[i, T] < 0)     # whole quote again on the first / other side of the line itself
    hit = back.any(); rows.append((i, int(hit) if hit or full else -1, int(line_.any()) if line_.any() or full else -1))
rows = np.array(rows); oi = out[rows[:, 0]]; dd = day[rows[:, 0]]
def share(m, col):
    v = [(rows[m & (dd == D), col].sum(), (m & (dd == D)).sum()) for D in np.unique(dd[m])]; v = np.array(v, float)
    g = np.random.default_rng(23); p = v[g.integers(0, len(v), (10000, len(v)))].sum(1); lo, hi = np.percentile(p[:, 0] / p[:, 1] * 100, [2.5, 97.5])
    return "%d of %d = %.1f of 100 (%.1f to %.1f)" % (rows[m, col].sum(), m.sum(), rows[m, col].mean() * 100, lo, hi)
for name in ("broke", "held"):
    print(name, "| then the whole way to the opposite finish line within 90 s:", share((oi == name) & (rows[:, 1] >= 0), 1), "| whole quote back over the level itself:", share((oi == name) & (rows[:, 2] >= 0), 2))
# the same for a price without direction: own steps of the last minute with a random sign, starting where the real one ended
g = np.random.default_rng(23); res = {"broke": [0, 0], "held": [0, 0]}
mid = (bid + ask) / 2
for i, a, b in rows:
    if a < 0: continue
    k = 60 + int(float(R[i]["resolution_s"])); T = np.flatnonzero(ok[i, :61]); m = mid[i, T] / wid[i]; dt = np.diff(T); st = np.diff(m)[dt == 1]
    if len(st) < 10: continue
    x0 = sgn[i] * (mid[i, k] - lev[i]) / wid[i]; H = 2 + (ask[i, k] - bid[i, k]) / wid[i] / 2
    P = x0 + np.cumsum(g.choice(st, (200, 90)) * g.choice([-1, 1], (200, 90)), 1)
    res[out[i]][0] += ((P >= H - eps) if out[i] == "broke" else (P <= -H + eps)).any(1).mean(); res[out[i]][1] += 1
for name, (a, b) in res.items(): print("no direction, after '%s': %.1f of 100 (%d visits)" % (name, a / b * 100, b))
# 2. the chain read literally: today's place in every later step
con_x = []
for i in range(len(R)):
    T = np.flatnonzero(ok[i, :61]); m = mid[i, T] / wid[i]; dt = np.diff(T); con_x.append(np.diff(m)[dt == 1])
later = B["later"]; H = 2 + u / 2; pn = np.full(len(R), np.nan); pn5 = pn.copy()
allx = np.concatenate([c / si for c, si in zip(con_x, s) if len(c) and si > 0]); allx = np.r_[allx, -allx]; q = np.quantile(allx, (np.arange(4000) + .5) / 4000)
gg = np.random.default_rng(5); q5 = np.quantile(gg.choice(q, (200000, 5)).sum(1), (np.arange(4000) + .5) / 4000)
for i in np.flatnonzero(later):
    for qq, arr in ((q, pn), (q5, pn5)):
        hu, hd = (z[i] + s[i] * qq >= H[i]).mean(), (z[i] + s[i] * qq <= -H[i]).mean()
        if hu + hd > 0: arr[i] = hu / (hu + hd)
held = B["held"]; dec = later & (day >= "2026-12-01")
for nm, arr in (("one-second steps", pn), ("five-second steps", pn5)):
    m = later & np.isfinite(arr); d = m & (day >= "2026-12-01")
    print("present place frozen,", nm, "| visits", m.sum(), "| says %.1f, came %.1f | December error %.4f (always saying the average: %.4f; solved properly: %.4f)" %
          (arr[m].mean() * 100, held[m].mean() * 100, ((held - arr)[d] ** 2).mean(), ((held[d] - held[later & (day < '2026-12-01')].mean()) ** 2).mean(), ((held - B['lim'])[d] ** 2).mean()))
    hi = m & (z > .75); print("   at the favourable edge (0.75 to 1 width): says %.1f, came %.1f, solved properly %.1f" % (arr[hi].mean() * 100, held[hi].mean() * 100, B["lim"][hi].mean() * 100))
x = B["form"]; print("clip needed:", int((np.abs(z[later]) >= H[later]).sum()), "of", int(later.sum()))
