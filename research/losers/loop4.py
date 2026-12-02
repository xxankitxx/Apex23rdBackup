"""1 Dec (late night), loops 5 and 6. Written before any result.

Loop 5: WHO the same-side rule covers. Live it covers the leader only. Here, on the recorded days through
        account_sim (ts-led account, no replay): the rule on each follower's own trades, on all three, and across
        books (any losing account trade closes that side to every book until the account trades the other side).
        And on the earlier year: does the rule hold on OTHER kinds of entry (fade20, fade60, orbfade)?
Loop 6: at an entry the rule refuses, buy the OTHER side instead (fastlab, the leader's recorded entry seconds on the
        recorded option quotes, the book's own exit ladder; in-sample: only a pass here earns a year test).

    py -3.13 research/losers/loop4.py            -> out/loop4.txt"""
import copy
import os
import pickle
import sys

import pandas as pd

ROOT = r"D:\ApexOptions"
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "research", "winners"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import loop3 as L3                                                        # noqa: E402

OUT = L3.OUT
FOLLOW = ("spot_orb45", "apex_edge")


def scopes(cond, LEAD):
    def lost_same(mine, t):
        return bool(mine and (mine[-1].get("pnl_rs") or 0) <= 0 and cond._side_of(mine[-1]) == cond._side_of(t))

    def own(books_):
        def f(m, t, closed):
            return m["book"] in books_ and lost_same([x for x in closed if x.get("src") == m["book"]], t)
        return f

    def cross(books_):                                                    # any losing account trade closes the side
        def f(m, t, closed):
            return m["book"] in books_ and lost_same(list(closed), t)
        return f

    def lead_to_followers(m, t, closed):                                  # the leader's own rule, and the followers stay off
        mine = [x for x in closed if x.get("src") == LEAD]               # the side the leader last lost on
        return lost_same(mine, t)

    return {
        "no rule": lambda m, t, closed: False,
        "S1 leader only (live from 2 Dec)": own((LEAD,)),
        "S2 leader + opening-range, each on its own": own((LEAD, "spot_orb45")),
        "S3 leader + pullback, each on its own": own((LEAD, "apex_edge")),
        "S4 all three, each on its own": own((LEAD,) + FOLLOW),
        "S5 across books: any account loss closes the side": cross((LEAD,) + FOLLOW),
        "S6 across books, but the leader only on its own": lambda m, t, c: (own((LEAD,))(m, t, c) if m["book"] == LEAD else cross(FOLLOW)(m, t, c)),
        "S7 the leader's lost side is closed to all three": lead_to_followers,
    }


def window(kind):
    import pools                                                          # noqa: F401  (V4 on every day)
    from apex.conductor import account_sim as AS
    from apex.engine import conductor as cond, rules as RU
    import addbook
    cond.SAME_SIDE_FROM = "9999-12-31"
    LEAD = cond.REGIME_V4_LEAD
    names = (LEAD,) + FOLLOW
    addbook.THREE = names
    days = addbook.load(kind); reg = RU.register_rules()
    out = {}
    for name, sc in scopes(cond, LEAD).items():
        per = {}
        for d, books in days.items():
            def admit(trig, m, t, closed, bk, d=d, sc=sc):
                return cond.regime_admit(d, m, t, closed=closed, now_s=trig) or ("variant" if sc(m, t, closed) else None)
            mem = [{"book": n, "tier": 1} for n in names]
            r = AS.simulate_day(d, copy.deepcopy({n: books[n] for n in names if n in books}), mem,
                                {n: i for i, n in enumerate(names)}, reg=reg, admit=admit)
            per[d] = (r["ret_day_pct"], r["n"], r["n"] - r["wins"])
        out[name] = per
    return out


def tab(P, title, per, base="no rule"):
    days = sorted(per[base]); h = len(days) // 2; first = set(days[:h])
    top3 = set(sorted(days, key=lambda d: -per[base][d][0])[:3])
    P(""); P(f"{title}: {len(days)} days, halves split at {days[h]}")
    P("  rule                                                 trades losing   day sum   change  1st half 2nd half  w/o 3 best  worst day")
    def parts(r):
        s = sum(v[0] for v in r.values()); s1 = sum(v[0] for d, v in r.items() if d in first)
        return s, s1, s - s1, sum(v[0] for d, v in r.items() if d not in top3)
    b = parts(per[base])
    for name, r in per.items():
        s, s1, s2, s3 = parts(r)
        P(f"  {name:52s} {sum(v[1] for v in r.values()):5d} {sum(v[2] for v in r.values()):5d}  {s:+8.1f}  {s - b[0]:+7.1f}  {s1 - b[1]:+7.1f}  {s2 - b[2]:+7.1f}   {s3 - b[3]:+7.1f}    {min(v[0] for v in r.values()):+6.1f}"
          + ("   <== up in both halves and without the best days" if s1 > b[1] and s2 > b[2] and s3 > b[3] else ""))


def year_other(P):
    C = pd.read_parquet(os.path.join(ROOT, "data", "research", "hist1s", "classes_run.parquet"))
    C = C[(C.src == "model chain") & (C.day < L3.WINDOW_FROM)]
    F = pd.read_parquet(os.path.join(ROOT, "data", "research", "hist1s", "expiry_fades.parquet"))
    sets = {b: C[C.book == b] for b in ("fade20", "fade60", "orbfade")}
    for v in sorted(F.variant.unique()):
        sets[f"expiry fade {v}"] = F[F.variant == v]
    for k, d in sets.items():
        by = {}
        for r in d.sort_values(["day", "i_in"]).to_dict("records"):
            by.setdefault(r["day"], []).append(dict(side=r["side"], ret=float(r["ret"]), peak=r.get("peak"),
                                                     i_in=int(r["i_in"]), i_out=int(r["i_out"])))
        per = {}
        for name, rule in (("no rule", None), ("same side after a loss", L3.r_live)):
            per[name] = {dd: (lambda tr: (L3.day_pct(tr), len(tr), sum(t["ret"] <= 0 for t in tr)))(L3.filt(rows, rule))
                         for dd, rows in by.items()}
        tab(P, f"YEAR  another kind of entry: {k}", per)


def opposite(P):
    from apex import fastlab as FL
    rows = [t for t in pickle.load(open(os.path.join(OUT, "trades.pkl"), "rb")) if t["book"] == "c20_9y"]
    days = sorted({t["day"] for t in rows})
    OTHER = {"CE": "PE", "PE": "CE"}
    modes = ("no rule", "same side after a loss: skip", "same side after a loss: buy the other side",
             "after any loss: buy the other side of the next signal")
    res = {m: {} for m in modes}; opp = []
    for d in days:
        try:
            D = FL.load_day(d)
        except Exception:
            D = None
        if D is None:
            continue
        sig = sorted((int(round(float(t["t_in"]) - D["t_open"])) - 1, t["rr"]) for t in rows if t["day"] == d)
        Pm = D["P"]
        for mode in modes:
            out, free, last = [], Pm["t0"], None
            for i, side in sig:
                if i < free or i > Pm["t1"]:
                    continue
                take = side
                lost = last is not None and last["ret"] <= 0
                if mode == modes[1] and lost and last["side"] == side:
                    continue
                if mode == modes[2] and lost and last["side"] == side:
                    take = OTHER[side]
                if mode == modes[3] and lost:
                    take = OTHER[side]
                j = FL.pick(D, i, take)
                t = FL.exit_ladder(D, i, take, j, Pm) if j is not None else None
                if t is None:
                    continue
                t["day"] = d; t["side"] = take; out.append(t); free = t["i_out"] + Pm["cool"]; last = t
                if take != side and mode == modes[2]:
                    opp.append(t["ret"])
            res[mode][d] = (FL.day_pct(out).get(d, 0.0) if out else 0.0, len(out), sum(t["ret"] <= 0 for t in out))
    tab(P, "WINDOW  the leader's recorded entries walked by fastlab", res)
    if opp:
        import numpy as np
        o = np.array(opp)
        P(f"  the other-side trades themselves: {len(o)}, won {int((o > 0).sum())}, mean {o.mean():+.2f} %, sum {o.sum():+.1f}")


def main():
    lines = []
    def P(s=""):
        print(s); lines.append(s)
    for kind in ("replay", "live"):
        tab(P, f"WINDOW  who the rule covers, the ts-led account, {kind}", window(kind))
    year_other(P)
    opposite(P)
    open(os.path.join(OUT, "loop4.txt"), "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    main()
