# three closing checks
from lib23 import *
g = np.random.default_rng(23)
# 1. the rule itself: quote of constant spread u round a gliding middle; hold = bid 2 widths above the level, break = ask 2 widths below (support); mirrored for resistance
def direct(z, u, step=.05, n=12000):
    x = np.full(n, z); up = dn = 0
    while len(x):
        x = x + step * g.standard_normal(len(x)); a, b = x - u / 2 >= 2, x + u / 2 <= -2; up += a.sum(); dn += b.sum(); x = x[~(a | b)]
    return up / (up + dn)
for z, u in ((.5, .5), (1., 1.), (-1., .2), (0., 2.)): print("place %+.1f, spread %.1f: direct %.1f, formula %.1f, spread forgotten %.1f of 100" % (z, u, direct(z, u) * 100, (0.5 + z / (4 + u)) * 100, (.5 + z / 4) * 100))
# 2. ruler during a test, without any teaching, December
sys.argv = ["x"]
src = open(W / "j_during.py", encoding="utf-8").read(); exec(src[src.index("src = open"):src.index("for h in (10, 30):")])
B = np.load(W / "b_out.npz"); sd_ = dict(zip(B["ids"], B["s"])); E_ = E
for h in (0, 10, 30):
    y, p, q, m, d = [], [], [], [], []
    for r in K:
        if float(r["resolution_s"]) <= h: continue
        j = at[(r["session"], r["key"], r["level_epoch"], r["side"], r["level"])]; c = state(j, r, 60 + h)
        if c: z, u = c[0][0], c[0][1]; s = sd_[ids[j]]; y.append(r["outcome"] == "held"); p.append(.5 + z / (4 + u + 1.5 * s)); q.append(.5 + z / (4 + u)); d.append(r["session"]); m.append(z)
    y, p, q, d, m = np.array(y, float), np.clip(p, 0, 1), np.clip(q, 0, 1), np.array(d), np.array(m); te = d >= "2026-12-01"
    per = np.array([[(y - p)[d == D].sum(), (d == D).sum()] for D in np.unique(d)]); b = per[g.integers(0, len(per), (10000, len(per)))].sum(1); lo, hi = np.percentile(b[:, 0] / b[:, 1] * 100, [2.5, 97.5])
    print("%2d s into the test, all 40 days: %d visits, held %.1f, ruler with the one-second step says %.1f, difference %+.1f (%+.1f to %+.1f); formula as printed says %.1f | December error: ruler %.5f, as printed %.5f" % (h, len(y), y.mean() * 100, p.mean() * 100, (y - p).mean() * 100, lo, hi, q.mean() * 100, ((y - p)[te] ** 2).mean(), ((y - q)[te] ** 2).mean()))
# 3. the proposed row with the evidence quality the page really had
D7 = np.load(W / "c_out.npz")["at_contact"]; a = np.abs(15 * (D7[:, 1] - D7[:, 0]))
Q = []
for dd in ("23", "24"):
    with open(ROOT / f"data/evidence/2026-12-{dd}.jsonl", "rb") as f:
        for l in f:
            if b'"trade":null' in l or b'"trade": null' in l or b'"halted":true' in l or b'"halted": true' in l: continue
            i = l.find(b'"detail":'); j = l.find(b']]', i)
            if i >= 0: Q.append(json.loads(l[i + 9:j + 2])[4][1] or 0)
Q = np.array(Q); x = g.choice(a, 200000) * g.choice(Q, 200000)
print("row of 7.D with today's quality (%d readings, middle %.2f): middle size %.2f, ninth tenth %.2f, 1 point or more %.1f %%" % (len(Q), np.median(Q), np.median(x), np.percentile(x, 90), (x >= 1).mean() * 100))
