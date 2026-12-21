"""Finalist 1 in detail: entries from 14:00, from minute 5 sold the first second the bid is 3 %+ over the entry."""
from lib import *
late = lambda H: (lambda d, b, t: hr(t) >= H)
xf = exit_x(late(14), "tpd", 3, M=5)
A = AK.alpha(); by, ref = AK.run(xform=xf); o = AK.score(by, ref); t2 = AK.two(xform=xf); print(AK.line("late14_m5_x3", o, t2))
key = lambda x: (x["src"], round(float(x["t_in"])))
ch = []
for d in AK.K.DAYS:
    a = {key(x): x for x in A["by"][d]}; n = {key(x): x for x in by[d]}
    for k in sorted(set(a) | set(n), key=lambda k: k[1]):
        x, y = a.get(k), n.get(k)
        ra = None if x is None else round(100 * (x["exit"] / x["entry"] - 1), 1); rn = None if y is None else round(100 * (y["exit"] / y["entry"] - 1), 1)
        if ra != rn:
            z = y or x; ch.append(dict(day=d, book=k[0], side=z["rr"], hour=round(hr(z), 2), alpha=ra, new=rn, held_alpha=None if x is None else round((x["t_out"] - x["t_in"]) / 60, 1), held_new=None if y is None else round((y["t_out"] - y["t_in"]) / 60, 1)))
for c in ch: print(c)
print("changed", len(ch), "losers turned winners", sum(1 for c in ch if c["alpha"] is not None and c["new"] is not None and c["alpha"] <= 0 < c["new"]),
      "winners cut", sum(1 for c in ch if c["alpha"] is not None and c["new"] is not None and c["alpha"] > c["new"] > 0), "winners turned losers", sum(1 for c in ch if c["alpha"] is not None and c["new"] is not None and c["alpha"] > 0 >= c["new"]))
print("14-15 Dec ledger:"); 
for r in t2["ledger"]: print("  ", r["day"], r["book"], r["side"], r["ret_pct"], r["money_after"])
json.dump(dict(changes=ch, score=brief("late14_m5_x3", o, t2)), open(os.path.join(HERE, "f1_detail.json"), "w"), indent=1)
