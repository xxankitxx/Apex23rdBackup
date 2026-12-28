# What a 7.D row (full quality, tiny value) would do to the shown market evidence on 23 and 24 December, while holding
from lib23 import *
import re
g = np.random.default_rng(23); pts = np.load(W / "c_out.npz")["at_contact"]; D7 = 15 * (pts[:, 1] - pts[:, 0])     # sizes the formula gave in December
out = []
for dd in ("23", "24"):
    with open(ROOT / f"data/evidence/2026-12-{dd}.jsonl", "rb") as f:
        for l in f:
            if b'"trade":null' in l or b'"trade": null' in l: continue
            i = l.find(b'"detail":'); j = l.find(b']]', i)
            if i < 0: continue
            if b'"halted":true' in l or b'"halted": true' in l: continue
            d = json.loads(l[i + 9:j + 2]); k = l.find(b'"reading":'); rd = json.loads(l[k + 10:l.find(b']', k) + 1])
            out.append([int(dd)] + [x for r in d[:6] for x in (r[1] or 0, r[3] or 0)] + [rd[1], rd[0], {"Insufficient evidence": 0, "Mixed": 1, "Well supported": 2, "Poorly supported": 3}.get(rd[3], -1), int(bool(rd[4]))])
A = np.array(out, float); print("held, not paused:", len(A))
bud = np.array([15, 20, 30, 12, 15, 8.]); q = A[:, 1:13:2]; p = A[:, 2:14:2]; cov, net = A[:, 13], A[:, 14]
print("coverage and net rebuilt from the rows: largest differences %.3f, %.3f" % (np.abs((q * bud).sum(1).clip(0, 100) - cov).max(), np.abs(p.sum(1) - net).max()))
print("support & resistance row today: quality middle %.2f (ninth tenth %.2f), covered points middle %.1f of 15; size middle %.2f, 1 point or more %.1f %%" % (np.median(q[:, 4]), np.percentile(q[:, 4], 90), np.median(q[:, 4] * 15), np.median(np.abs(p[:, 4])), (np.abs(p[:, 4]) >= 1).mean() * 100))
ev = lambda n, c: np.where(c >= 25, np.clip(n / c, -1, 1), np.nan) * 100
now = ev(net, cov); c2 = np.minimum(100, cov - 15 * q[:, 4] + 15); n2 = net - p[:, 4] + g.choice(D7, len(A)); new = ev(n2, c2); c0 = cov - 15 * q[:, 4]; none = ev(net - p[:, 4], c0)
for nm, x in (("7.D row, full quality", new), ("no such row at all", none)):
    d = np.abs(x) - np.abs(now); print("%-24s evidence reading changes by: middle %.1f, ninth tenth %.1f, largest %.1f points of 100; closer to zero in %.0f of 100 seconds; other side in %.1f" % (nm, np.nanmedian(np.abs(x - now)), np.nanpercentile(np.abs(x - now), 90), np.nanmax(np.abs(x - now)), np.nanmean(d < 0) * 100, np.nanmean(np.sign(x) != np.sign(now)) * 100))
print("enough covered for a grade (75 of 100): today %.0f of 100 seconds, with a full-quality row %.0f" % ((cov >= 75).mean() * 100, (c2 >= 75).mean() * 100))
print("in the one total while holding (one of nine readings): middle change %.2f, ninth tenth %.2f points" % (np.nanmedian(np.abs(new - now)) / 9, np.nanpercentile(np.abs(new - now), 90) / 9))
print("the row's own half point: %.3f of the one total; all 15 points: %.2f" % (np.median(np.abs(D7)) / np.median(c2) / 9 * 100, 15 / np.median(c2) / 9 * 100))
