"""1 Dec (late night), owner: "keep working in loops and keep trying various permutations and combinations".

Loop 4: the family around the one rule that held on independent data (same side after a loss). Every variant below
was written before any result. Two samples:
  YEAR    the earlier year, never used to tune (data/research/hist1s): c20_9x and c20_9y_st15 on normal days,
          expiry_real (48 expiry days, real option seconds). A rule is a filter on the recorded sequence.
  WINDOW  the recorded days: the ts-led account (ts_c20_9y, spot_orb45, apex_edge) through account_sim, replay of
          doc 119 (26 days) and the live record. No replay is run.
Marks: against the book as it is AND against the live rule (R1), in both halves, without the three best days, and
by the count of losing trades.

    py -3.13 research/losers/loop3.py            -> out/loop3.txt"""
import copy
import os
import sys

import numpy as np
import pandas as pd

ROOT = r"D:\ApexOptions"
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "research", "winners"))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
OUTFILE = "loop3.txt"
WINDOW_FROM = "2026-10-19"          # the table repeats 21 Oct-13 Nov from a second price source, and those days are the window

# ---- the rules: f(t, taken, seen) -> True = refuse. t/taken/seen rows: side, ret, peak (% or None), i_in, i_out (s)
# taken = the trades the account took before t; seen = every trade of the book before t (taken or not)


def _last(L):
    return L[-1] if L else None


def r_live(t, taken, seen):
    p = _last(taken)
    return bool(p and p["ret"] <= 0 and p["side"] == t["side"])


def r_big(x):
    def f(t, taken, seen):
        p = _last(taken)
        return bool(p and p["ret"] <= -x and p["side"] == t["side"])
    return f


def r_lapse(mins):
    def f(t, taken, seen):
        p = _last(taken)
        return bool(p and p["ret"] <= 0 and p["side"] == t["side"] and t["i_in"] - p["i_out"] < mins * 60)
    return f


def r_book(t, taken, seen):                      # the live rule, lifted when the skipped same-side trade came out a winner
    p = _last(seen)
    return bool(p and p["ret"] <= 0 and p["side"] == t["side"])


def r_two(t, taken, seen):                       # only after two same-side losers in a row (the book's sequence)
    return bool(len(seen) >= 2 and all(p["ret"] <= 0 and p["side"] == t["side"] for p in seen[-2:]))


def r_neverup(pk):
    def f(t, taken, seen):
        p = _last(taken)
        return bool(p and p["ret"] <= 0 and p["side"] == t["side"] and p.get("peak") is not None and p["peak"] < pk)
    return f


def r_alt(t, taken, seen):                       # never the same side twice running, whatever the result
    p = _last(taken)
    return bool(p and p["side"] == t["side"])


def r_soon(mins):                                # same side after a loss only when it comes back quickly (within mins)
    def f(t, taken, seen):
        p = _last(taken)
        return bool(p and p["ret"] <= 0 and p["side"] == t["side"] and t["i_in"] - p["i_out"] >= mins * 60)
    return f


def r_day2(t, taken, seen):                      # the live rule, and a side that has lost twice today is closed for the day
    if r_live(t, taken, seen):
        return True
    return sum(1 for p in taken if p["ret"] <= 0 and p["side"] == t["side"]) >= 2


def r_net(t, taken, seen):                       # refuse a side whose taken trades today sum to a loss
    s = [p["ret"] for p in taken if p["side"] == t["side"]]
    return bool(s and sum(s) < 0)


RULES = {
    "the book as it is": None,
    "R1 the live rule (same side after a loss)": r_live,
    "R2 only after a loss of 3 % or more": r_big(3),
    "R2 only after a loss of 5 % or more": r_big(5),
    "R2 only after a loss of 8 % or more": r_big(8),
    "R3 the refusal lapses after 30 minutes": r_lapse(30),
    "R3 the refusal lapses after 60 minutes": r_lapse(60),
    "R3 the refusal lapses after 120 minutes": r_lapse(120),
    "R4 lifted when the skipped trade won": r_book,
    "R5 only after two same-side losers running": r_two,
    "R6 only when the loser never showed +5 %": r_neverup(5),
    "R6 only when the loser never showed +10 %": r_neverup(10),
    "R7 never the same side twice running": r_alt,
    "R8 refused only when 30 minutes or more later": r_soon(30),
    "R9 live rule + a side that lost twice is closed": r_day2,
    "R10 refuse a side that is net down today": r_net,
}


def filt(rows, rule):
    taken, seen = [], []
    for t in rows:
        if rule is None or not rule(t, taken, seen):
            taken.append(t)
        seen.append(t)
    return taken


def day_pct(tr):
    c = 1.0
    for t in tr:
        c *= 1.0 + t["ret"] / 100.0
    return 100.0 * (c - 1.0)


def year_sets():
    C = pd.read_parquet(os.path.join(ROOT, "data", "research", "hist1s", "classes_run.parquet"))
    C = C[(C.src == "model chain") & (C.day < WINDOW_FROM)]              # one price source; the recorded window's days out
    X = pd.read_parquet(os.path.join(ROOT, "data", "research", "hist1s", "expiry_real.parquet"))
    exp_days = set(X.day)
    S = {}
    for b in ("c20_9x", "c20_9y_st15"):
        d = C[(C.book == b) & ~C.day.isin(exp_days)].sort_values(["day", "i_in"])
        S[f"{b}, normal days"] = d
    S["expiry days, real option seconds"] = X.sort_values(["day", "i_in"])
    out = {}
    for k, d in S.items():
        by = {}
        for r in d.to_dict("records"):
            by.setdefault(r["day"], []).append(dict(side=r["side"], ret=float(r["ret"]), peak=r.get("peak"),
                                                     i_in=int(r["i_in"]), i_out=int(r["i_out"]), exp=k.startswith("expiry")))
        out[k] = by
    return out


def table(P, title, per_rule):
    """per_rule: {rule: {day: (day %, trades, losing)}}"""
    days = sorted(next(iter(per_rule.values())))
    h = len(days) // 2; first = set(days[:h])
    base = per_rule["the book as it is"]
    top3 = set(sorted(days, key=lambda d: -base[d][0])[:3])
    P(""); P(f"{title}: {len(days)} days, halves split at {days[h]}")
    P("  rule                                              trades losing   day sum   vs as-is: 1st half 2nd half  w/o 3 best | vs R1: 1st half 2nd half | worst day")
    def parts(r):
        s1 = sum(v[0] for d, v in r.items() if d in first); s = sum(v[0] for v in r.values())
        return s, s1, s - s1, sum(v[0] for d, v in r.items() if d not in top3)
    b = parts(base); l = parts(per_rule["R1 the live rule (same side after a loss)"])
    res = {}
    for name, r in per_rule.items():
        s, s1, s2, s3 = parts(r); n = sum(v[1] for v in r.values()); lo = sum(v[2] for v in r.values())
        ok0 = s1 > b[1] and s2 > b[2] and s3 > b[3]
        ok1 = s1 > l[1] and s2 > l[2]
        res[name] = dict(s=s, n=n, lo=lo, ok0=ok0, ok1=ok1, d1=s1 - l[1], d2=s2 - l[2])
        P(f"  {name:52s} {n:5d} {lo:5d}  {s:+8.1f}            {s1 - b[1]:+7.1f}  {s2 - b[2]:+7.1f}   {s3 - b[3]:+7.1f}   |      {s1 - l[1]:+7.1f}  {s2 - l[2]:+7.1f}  |  {min(v[0] for v in r.values()):+6.1f}"
          + ("  beats as-is" if ok0 else "") + ("  BEATS R1" if ok1 else ""))
    return res


def window(kind):
    """the ts-led account on the recorded days with each rule as the leader's admission."""
    import pools                                                          # V4 on every day, two refusals off
    from apex.conductor import account_sim as AS
    from apex.engine import conductor as cond, rules as RU
    import addbook
    cond.SAME_SIDE_FROM = "9999-12-31"                                    # the engine's own rule off: the variant decides
    LEAD = cond.REGIME_V4_LEAD
    names = (LEAD, "spot_orb45", "apex_edge")
    addbook.THREE = names
    days = addbook.load(kind)
    reg = RU.register_rules()
    t0 = {}

    def row(d, x):
        e = float(x.get("entry") or 0) or None
        return dict(side=cond._side_of(x), ret=float(x.get("ret_pct") or 0),
                    peak=(100.0 * (float(x["peak_bid"]) / e - 1.0) if e and x.get("peak_bid") else None),
                    i_in=float(x.get("trigger_t") or x.get("t_in") or 0), i_out=float(x.get("t_out") or 0), exp=str(x.get("expiry")) == d)

    out = {}
    for name, rule in RULES.items():
        per = {}
        for d, books in days.items():
            if LEAD not in books:
                continue
            def admit(trig, m, t, closed, bk, d=d, rule=rule):
                msg = cond.regime_admit(d, m, t, closed=closed, now_s=trig)
                if msg or rule is None or m["book"] != LEAD:
                    return msg
                taken = [row(d, x) for x in closed if x.get("src") == LEAD]
                seen = [row(d, x) for x in bk[LEAD]["trades"] if float(x.get("t_out") or 0) <= trig]
                return "variant" if rule(row(d, t), taken, seen) else None
            mem = [{"book": n, "tier": 1} for n in names]
            r = AS.simulate_day(d, copy.deepcopy({n: books[n] for n in names if n in books}), mem,
                                {n: i for i, n in enumerate(names)}, reg=reg, admit=admit)
            per[d] = (r["ret_day_pct"], r["n"], r["n"] - r["wins"])
        out[name] = per
    return out


def main():
    lines = []
    def P(s=""):
        print(s); lines.append(s)
    allres = {}
    for k, by in year_sets().items():
        per = {name: {d: (lambda tr: (day_pct(tr), len(tr), sum(t["ret"] <= 0 for t in tr)))(filt(rows, rule))
                      for d, rows in by.items()} for name, rule in RULES.items()}
        allres["YEAR " + k] = table(P, "YEAR  " + k, per)
    for kind in ("replay", "live"):
        allres["WINDOW " + kind] = table(P, f"WINDOW  the ts-led account, {kind}", window(kind))
    P(""); P("across the five tables (3 year, 2 window): how often each rule beats the book as it is / beats R1 in both halves")
    for name in RULES:
        a = sum(allres[k][name]["ok0"] for k in allres); b = sum(allres[k][name]["ok1"] for k in allres)
        yr = sum(allres[k][name]["ok1"] for k in allres if k.startswith("YEAR"))
        P(f"  {name:52s} beats as-is {a}/5   beats R1 {b}/5 (year {yr}/3)")
    open(os.path.join(OUT, OUTFILE), "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    main()
