"""s09: three last checks.

 A. Does a BOOK's whole record persist, even if its cells do not? Rank correlation, day by day, between each book's
    mean return per trade on the earlier days and on day d (books with at least 10 earlier trades).
 B. The simplest selector of all: ONE filler a day, the candidate with the best earlier record (walk-forward), behind
    the c20 books. F1 = whole record, best mean per trade; F1t = whole record, best t-value; F2 = record of the same
    kind of day (expiry / normal), best mean. Eligible: >= 10 trades on >= 3 earlier days, mean > 0, median day > 0.
 C. How fragile is the best cell variant of s03 (S4 = expiry x time of day x range efficiency)? Its cuts moved a little.

    py -3.13 -B s09_more.py            (about two minutes)
"""
import json
import os
import sys
import time

import numpy as np
from scipy.stats import spearmanr

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a19_selector")
import sel
from sel import lab

HERE = os.path.dirname(os.path.abspath(__file__))
CAND = sel.C20 + sel.REPS
ELIG = sel.T(10, 3)


def rank_ic(universe, min_prior=10, min_today=1):
    idx = sel.index((), "book")
    out = []
    for day in sel.DAYS[3:]:
        xs, ys = [], []
        for (book, _c), e in idx.items():
            if not universe(book) or day not in e:
                continue
            prior = [r for d in sel.DAYS if d < day and d in e for r in e[d][0]]
            if len(prior) < min_prior or len(e[day][0]) < min_today:
                continue
            xs.append(float(np.mean(prior))); ys.append(float(np.mean(e[day][0])))
        if len(xs) >= 8:
            out.append((day, len(xs), float(spearmanr(xs, ys)[0])))
    return out


def pick(day, cells, by):
    """the one filler for `day`: the eligible candidate with the best earlier record (None if nobody is eligible)."""
    best = None
    c = tuple(sel.item(k, {"exp": day in sel.EXPIRY}) for k in cells)
    for book in sel.REPS:
        st = sel.record(book, c, day, cells)
        if sel.passes(st, ELIG) is not True:
            continue
        rets = [r for d in sel.DAYS if d < day for r in (sel.index(cells).get((book, c), {}).get(d, ([], None))[0])]
        score = st["mean"] if by == "mean" else st["mean"] / (np.std(rets, ddof=1) / len(rets) ** 0.5 + 1e-9)
        if best is None or score > best[0]:
            best = (score, book)
    return None if best is None else best[1]


if __name__ == "__main__":
    t0 = time.time()
    out = {}
    print("A. rank correlation between a book's earlier mean return and its mean return on day d (whole record)")
    reps = set(CAND)
    for tag, uf in (("all books", lambda b: True), ("the 30 candidates", lambda b: b in reps), ("books outside the c20 group", lambda b: sel.group(b) != "c20")):
        ic = rank_ic(uf)
        v = [x[2] for x in ic]
        t = np.mean(v) / (np.std(v, ddof=1) / len(v) ** 0.5)
        out[f"rank_ic {tag}"] = {"days": len(v), "mean": round(float(np.mean(v)), 3), "positive_days": int(sum(x > 0 for x in v)), "t": round(float(t), 2),
                                 "by_day": {d[5:]: (n, round(r, 2)) for d, n, r in ic}}
        print(f"  {tag:28s} mean rank correlation {np.mean(v):+.3f} over {len(v)} days, positive on {sum(x > 0 for x in v)}, t {t:+.2f}   " +
              "  ".join(f"{d[5:]} {r:+.2f}" for d, n, r in ic))

    base = sel.account2(sel.C20)
    print("\nB. one filler a day, chosen walk-forward")
    for tag, cells, by in (("F1 whole record, best mean", (), "mean"), ("F1t whole record, best t", (), "t"), ("F2 same kind of day, best mean", ("exp",), "mean")):
        P = {day: pick(day, cells, by) for day in sel.DAYS}
        print(f"  {tag}: the filler by day:", {d[5:]: P[d] for d in sel.DAYS})

        def adm(day, P=P):
            def admit(trig, m, t, taken, books):
                return None if (m["book"] in sel.C20 or m["book"] == P[day]) else "not today's filler"
            return admit
        for mode, to in (("plain", False), ("fillers + take-over", True)):
            r = sel.account2(sel.tiered(CAND) if to else CAND, adm, takeover=to)
            c = lab.compare(r, base, show=False)
            s = lab.summary(r)
            nc = [t for d in r for t in r[d]["trades"] if t["src"] not in sel.C20]
            out[f"{tag} / {mode}"] = {"sum": s["sum_pct"], "diff": c["sum_diff"], "better": c["better"], "worse": c["worse"], "p": c["p_signflip"], "by_day": c["by_day"],
                                      "non_c20_trades": len(nc), "non_c20_winners": sum(t["pnl_rs"] > 0 for t in nc), "fillers": P}
            print(sel.line(f"  {tag} / {mode}", r, base))
            print("      by day:", "  ".join(f"{d[5:]} {v:+.0f}" for d, v in c["by_day"].items()))

    print("\nC. the best cell variant of s03 (S4), its cuts moved a little (plain account)")
    S4 = ("exp", "tod", "er")
    for tag, kw in (("S4 as run (er 0.10; 11:30 / 13:30)", {}), ("S4 er cut 0.08", {"er_cut": 0.08}), ("S4 er cut 0.12", {"er_cut": 0.12}),
                    ("S4 clock cuts 11:00 / 13:00", {"tod_cuts": (11 * 3600, 13 * 3600)}), ("S4 clock cuts 12:00 / 14:00", {"tod_cuts": (12 * 3600, 14 * 3600)}),
                    ("S4 with before/after 12:30 for the clock", None)):
        r = sel.run(CAND, ("exp", "half", "er"), sel.T1, "add", "book") if kw is None else sel.run(CAND, S4, sel.T1, "add", "book", **kw)
        c = lab.compare(r, base, show=False)
        out[tag] = {"sum": lab.summary(r)["sum_pct"], "diff": c["sum_diff"], "better": c["better"], "worse": c["worse"], "p": c["p_signflip"], "by_day": c["by_day"]}
        print(sel.line("  " + tag, r, base))
    json.dump(out, open(os.path.join(HERE, "s09_results.json"), "w"), indent=1, default=str)
    print(f"\n{time.time() - t0:.0f} s")
