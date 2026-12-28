# how many different trades a day the two live books give, one at a time (first come, Pullback first)
from lib23 import *
from collections import defaultdict
R = defaultdict(list); acc = defaultdict(int); days = set()
for r in read(DOCS / "195B_QUOTE_PATH_AUDIT_25DEC.csv", ["session", "book", "t_in", "t_out", "hold_s", "selected", "key", "outcome_rs"]):
    days.add(r["session"])
    if r["selected"] == "1": acc[r["session"]] += 1
    if r["book"] in ("apex_edge", "spot_orb45"):
        ti = float(r["t_in"]); to = num(r["t_out"], ti + num(r["hold_s"], 0)); R[r["session"]].append((ti, 0 if r["book"] == "apex_edge" else 1, to, r["book"], num(r["outcome_rs"])))
first = {b: min(d for d in R if any(x[3] == b for x in R[d])) for b in ("apex_edge", "spot_orb45")}
start = max(first.values()); D = sorted(d for d in days if d >= start); n = []; tot = 0; win = 0
for d in D:
    busy = 0; c = 0
    for ti, _, to, b, o in sorted(R.get(d, [])):
        if ti >= busy: c += 1; busy = to; win += o > 0
    n.append(c)
n = np.array(n)
print("first day of each book:", first, "| days since both exist:", len(D), D[0], "to", D[-1])
print("one trade at a time: %d trades on %d days = %.1f a day (middle %.0f, days without a trade %d); winners after charges %d" % (n.sum(), len(n), n.mean(), np.median(n), (n == 0).sum(), win))
print("the account of the document: %d trades on %d days = %.1f a day; December %.1f" % (sum(acc.values()), len(acc), sum(acc.values()) / len(acc), np.mean([v for k, v in acc.items() if k >= "2026-12"])))
for gain, nm in ((.00169, "gain as measured at the touch"), (.00169 / 2, "half of it"), (.01, "six times as large: 10 points in the right direction")):
    N = 7.85 / gain; print("%-52s %6.0f trades = %5.0f days at %.1f a day = %.1f years of 248 days" % (nm, N, N / n.mean(), n.mean(), N / n.mean() / 248))
