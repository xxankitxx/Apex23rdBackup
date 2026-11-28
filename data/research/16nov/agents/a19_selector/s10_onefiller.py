"""s10: the one-filler selector F2 of s09 looked good with take-over (better on 7 days, worse on 0). Is that the
SELECTION, or would any eligible filler have done it?  And does it survive small changes?

F2: on day d the filler is the candidate with the best mean return per trade on the EARLIER days of the same kind
(expiry / normal), among candidates with >= 10 trades on >= 3 such days, a positive mean and a positive median day.
It is a tier-2 filler behind the five c20 books; a c20 trigger takes the account over.

    py -3.13 -B s10_onefiller.py            (about two and a half minutes)
"""
import json
import os
import random
import sys
import time

import numpy as np

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a19_selector")
import sel
from sel import lab

HERE = os.path.dirname(os.path.abspath(__file__))
CAND = sel.C20 + sel.REPS
KIND = ("exp",)


def eligible(day, pool, test):
    c = ("E" if day in sel.EXPIRY else "N",)
    out = []
    for book in pool:
        st = sel.record(book, c, day, KIND)
        if sel.passes(st, test) is True:
            rets = [r for d in sel.DAYS if d < day for r in (sel.index(KIND).get((book, c), {}).get(d, ([], None))[0])]
            out.append((book, st["mean"], st["mean"] / (np.std(rets, ddof=1) / len(rets) ** 0.5 + 1e-9), st["n"], st["days"]))
    return out


def picks(pool, test, by="mean", top=1):
    P = {}
    for day in sel.DAYS:
        e = sorted(eligible(day, pool, test), key=lambda x: -(x[1] if by == "mean" else x[2]))
        P[day] = [x[0] for x in e[:top]]
    return P


def account(P, members, takeover=True):
    def adm(day):
        def admit(trig, m, t, taken, books):
            return None if (m["book"] in sel.C20 or m["book"] in P[day]) else "not today's filler"
        return admit
    return sel.account2(sel.tiered(members) if takeover else members, adm, takeover=takeover)


if __name__ == "__main__":
    t0 = time.time()
    base = sel.account2(sel.C20)
    out = {}
    E10 = sel.T(10, 3)
    print("eligible candidates by day (book, earlier mean % a trade, trades, days):")
    for day in sel.DAYS:
        e = sorted(eligible(day, sel.REPS, E10), key=lambda x: -x[1])
        if e:
            print(f"  {day}: " + ", ".join(f"{b} {m:+.1f} ({n}/{d})" for b, m, _t, n, d in e))
    P = picks(sel.REPS, E10)
    f2 = account(P, CAND)
    print(sel.line("F2 as defined, fillers + take-over", f2, base))
    print("\nF2's filler trades (take-over on):")
    for day in sel.DAYS:
        for t in f2[day]["trades"]:
            if t["src"] not in sel.C20:
                print(f"  {day} {t['src']:14s} {t.get('time_in') or '':>9s} {t['rr']} {t['strike']:.0f}  in {t['entry']:7.2f} out {t['exit']:7.2f}  {t['ret_pct']:+7.2f} %  {str(t.get('reason'))[:44]}")
    nc = [t for d in f2 for t in f2[d]["trades"] if t["src"] not in sel.C20]
    out["F2"] = {"sum": lab.summary(f2)["sum_pct"], "filler_trades": len(nc), "filler_winners": sum(t["pnl_rs"] > 0 for t in nc),
                 "filler_sum_ret": round(sum(t["ret_pct"] for t in nc), 1), "filler_days": len({d for d in f2 for t in f2[d]["trades"] if t["src"] not in sel.C20}),
                 "picks": P, "diff_by_day": lab.compare(f2, base, show=False)["by_day"]}
    print("  ", {k: out["F2"][k] for k in ("filler_trades", "filler_winners", "filler_sum_ret", "filler_days")})

    print("\nsmall changes to F2 (each line: plain, then fillers + take-over):")
    bt = lab.books_table().set_index("book")
    ALLB = [b for b in bt.index if b not in sel.C20 and bt.loc[b, "family"] not in ("account", "control", "raw", "c20", "c20_twin") and b not in sel.CONTROLS]
    variants = [("F2 as defined", sel.REPS, E10, "mean", 1), ("eligible from 5 trades", sel.REPS, sel.T(5, 3), "mean", 1),
                ("best t-value instead of best mean", sel.REPS, E10, "t", 1), ("the best two as fillers", sel.REPS, E10, "mean", 2),
                (f"picked among every non-c20 book ({len(ALLB)})", ALLB, E10, "mean", 1), ("no median-day condition", sel.REPS, sel.T(10, 3, median_day_pos=False), "mean", 1)]
    for tag, pool, test, by, top in variants:
        Pv = picks(pool, test, by, top)
        mem = sel.C20 + list(pool)
        for mode, to in (("plain", False), ("take-over", True)):
            r = account(Pv, mem, to)
            c = lab.compare(r, base, show=False)
            out[f"{tag} / {mode}"] = {"sum": lab.summary(r)["sum_pct"], "diff": c["sum_diff"], "better": c["better"], "worse": c["worse"], "p": c["p_signflip"],
                                      "by_day": c["by_day"], "picks": Pv}
            print(sel.line(f"  {tag[:34]} / {mode}", r, base))
        print("      fillers:", {d[5:]: v for d, v in Pv.items() if v})

    print("\nnull: a RANDOM eligible candidate as the day's filler (take-over on), 40 draws")
    rnd = random.Random(19)
    El = {day: [x[0] for x in eligible(day, sel.REPS, E10)] for day in sel.DAYS}
    diffs, bw = [], []
    for i in range(40):
        Pr = {day: ([rnd.choice(El[day])] if El[day] else []) for day in sel.DAYS}
        r = account(Pr, CAND)
        c = lab.compare(r, base, show=False)
        diffs.append(c["sum_diff"]); bw.append((c["better"], c["worse"]))
    diffs.sort()
    obs = lab.compare(f2, base, show=False)["sum_diff"]
    out["null"] = {"n": len(diffs), "mean": round(float(np.mean(diffs)), 1), "sd": round(float(np.std(diffs, ddof=1)), 1), "min": diffs[0], "median": diffs[len(diffs) // 2],
                   "max": diffs[-1], "share_above_zero": round(sum(d > 0 for d in diffs) / len(diffs), 3), "F2": obs,
                   "p_F2_vs_null": round((1 + sum(d >= obs - 1e-9 for d in diffs)) / (len(diffs) + 1), 3),
                   "draws_better_on_7_worse_on_0": sum(1 for b, w in bw if w == 0 and b >= 7)}
    print("  ", out["null"])
    always = {}
    for b in ("lvl_trail_re", "spot_dual", "t28_fill"):
        Pa = {day: [b] for day in sel.DAYS}
        r = account(Pa, CAND)
        c = lab.compare(r, base, show=False)
        always[b] = {"diff": c["sum_diff"], "better": c["better"], "worse": c["worse"], "by_day": c["by_day"]}
        print(sel.line(f"  (in-sample rival) {b} as the filler every day", r, base))
        print("      by day:", "  ".join(f"{d[5:]} {v:+.0f}" for d, v in c["by_day"].items()))
    out["always"] = always
    json.dump(out, open(os.path.join(HERE, "s10_results.json"), "w"), indent=1, default=str)
    print(f"\n{time.time() - t0:.0f} s")
