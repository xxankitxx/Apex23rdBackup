"""1 Dec (late night): the noise-area breakout (pub1.py: above zero in both periods in all five versions) checked harder.
  A  four years: with the same-side rule; on the 145 sessions that have REAL option bars (real against model);
     one account with the leader's pattern (pattern first, the breakout when the account is free)
  B  the recorded days per second (apex.fastlab, real option quotes, the book's own exit ladder for the day type):
     the breakout alone, with the same-side rule, and beside the leader's recorded entries in one account.
     These days chose nothing about the breakout: its rule comes from the paper and its band from the 14 days before.

    py -3.13 research/published/pub2.py            -> research/published/out/pub2.txt"""
import os
import pickle
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pub1 as P1                                                         # noqa: E402
import lab1, h4                                                           # noqa: E402
from apex import fastlab as FL                                            # noqa: E402

OUT = P1.OUT


def same_side(tr, key="b_in"):
    out, last = [], None
    for t in sorted(tr, key=lambda t: t[key]):
        if last is not None and last["ret"] <= 0 and last["side"] == t["side"]:
            continue
        out.append(t); last = t
    return out


def merge(first, second, kin="b_in", kout="b_out", cool=1):
    """one account: `first` keeps its trades, `second` fills the free time"""
    out = list(first)
    for t in sorted(second, key=lambda t: t[kin]):
        if all(t[kin] >= a[kout] + cool or t[kout] + cool <= a[kin] for a in out):
            out.append(t)
    return sorted(out, key=lambda t: t[kin])


def dpct(tr):
    c = 1.0
    for t in tr:
        c *= 1 + t["ret"] / 100.0
    return 100 * (c - 1)


def line(P, name, per, split=None):
    """per: {day: [trades]}"""
    days = sorted(per); h = set(days[: len(days) // 2]) if split is None else {d for d in days if d < split}
    r = np.array([t["ret"] for d in days for t in per[d]])
    if not len(r):
        P(f"  {name:62s} no trades"); return
    s1 = sum(dpct(per[d]) for d in days if d in h); s2 = sum(dpct(per[d]) for d in days if d not in h)
    P(f"  {name:62s} {len(r):5d} trades {int((r <= 0).sum()):5d} losing {100 * (r > 0).mean():3.0f} % won, mean {r.mean():+5.2f} %, day sum {s1 + s2:+8.1f} "
      f"({s1:+8.1f} / {s2:+8.1f}), worst day {min(dpct(per[d]) for d in days):+6.1f}, days up {sum(dpct(per[d]) > 0 for d in days)} down {sum(dpct(per[d]) < 0 for d in days)}")


def part_a(P):
    ALL = [D for D in h4.load() if D["day"] < P1.WINDOW]
    V, ctx = P1.variants(ALL)
    nm = {v[0]: v for v in V}
    every, half = nm["N noise-area break, checked every minute"], nm["N noise-area break, checked on the half hours"]
    C = pd.read_parquet(os.path.join(P1.W, "h1", "composite.parquet")); C = C[(C.set == "pattern alone") & (C.day < P1.WINDOW)]
    pat = {d: g.to_dict("records") for d, g in C.groupby("day")}
    R = {k: {} for k in ("every", "half", "every_real", "every_model_same")}
    optdays = set(pd.read_parquet(os.path.join(P1.W, "h1", "opt.parquet"), columns=["day"]).day)
    for D in ALL:
        if D["dte0"]:
            continue
        x = ctx(D)
        if x is None:
            continue
        d = D["day"]
        R["every"][d] = lab1.run(D, every[1](D, x), model=True)
        R["half"][d] = lab1.run(D, half[1](D, x), model=True)
        if d in optdays:                                                  # h4's cache carries no option bars: load them
            Dr = lab1.load_day(d, exp=D["expiry"], dte=D["dte"], vix=D["vix"], with_opt=True)
            if Dr["opt"] is not None:
                R["every_real"][d] = lab1.run(Dr, every[1](D, x), model=False)
                R["every_model_same"][d] = R["every"][d]
    P("A  FOUR YEARS, non-expiry days (found before 2025 / judged after)")
    for k, lab in (("every", "breakout, every minute"), ("half", "breakout, half hours")):
        line(P, lab, R[k], P1.SPLIT)
        line(P, lab + ", same-side rule", {d: same_side(t) for d, t in R[k].items()}, P1.SPLIT)
    days = sorted(set(R["every"]) & set(pat))
    line(P, "the leader's pattern alone (same days)", {d: pat[d] for d in days}, P1.SPLIT)
    line(P, "the leader's pattern alone, same-side rule", {d: same_side(pat[d]) for d in days}, P1.SPLIT)
    line(P, "ONE ACCOUNT: pattern first, breakout fills (both same-side)", {d: merge(same_side(pat[d]), same_side(R["every"][d])) for d in days}, P1.SPLIT)
    line(P, "ONE ACCOUNT: breakout first, pattern fills (both same-side)", {d: merge(same_side(R["every"][d]), same_side(pat[d])) for d in days}, P1.SPLIT)
    P(f"  the {len(R['every_real'])} sessions with REAL option bars ({min(R['every_real'], default='-')} to {max(R['every_real'], default='-')}; halves of those days):")
    line(P, "  breakout, every minute, real option bars", R["every_real"])
    line(P, "  the same sessions, model option", R["every_model_same"])


def minute_closes():
    F = pd.read_parquet(os.path.join(P1.W, "h1", "fut.parquet"))
    F = F[F.expiry == F.groupby("day").expiry.transform("min")].sort_values(["day", "ts"])
    out = {}
    for d, g in F.groupby("day"):
        c = g.c.to_numpy(float)
        if len(c) >= 300:
            out[d] = (float(g.o.iloc[0]), np.pad(c, (0, max(0, 375 - len(c))), mode="edge")[:375])
    return out


def part_b(P):
    MC = minute_closes()
    Ds = {}
    for d in FL.days():
        try:
            Ds[d] = FL.load_day(d)
        except Exception:
            continue
    for d, D in Ds.items():                                               # the tape's own minute closes for its days
        f = FL._ffill0(D["fwd"]); n = min(375, (len(f) - 1) // 60)
        c = np.array([f[60 * (m + 1)] for m in range(n)]); c = np.pad(c, (0, 375 - n), mode="edge")
        o = float(f[np.flatnonzero(f > 0)[0]]) if (f > 0).any() else float(c[0])
        MC[d] = (o, c)
    order = sorted(MC)
    rows = [t for t in pickle.load(open(os.path.join(P1.ROOT, "research", "losers", "out", "trades.pkl"), "rb")) if t["book"] == "c20_9y"]
    res = {k: {} for k in ("noise", "lead")}
    for d, D in Ds.items():
        i = order.index(d)
        if i < 14:
            continue
        prev = [MC[x] for x in order[i - 14: i]]
        prof = np.mean([np.abs(c / o - 1.0) for o, c in prev], axis=0)
        o, c = MC[d]; pc = float(prev[-1][1][-1])
        up, dn = max(o, pc) * (1 + prof), min(o, pc) * (1 - prof)
        sig, state = [], 0
        for b in range(5, 345):
            s = 1 if c[b] > up[b] else -1 if c[b] < dn[b] else 0
            if s != 0 and s != state:
                sig.append((60 * (b + 1), "CE" if s > 0 else "PE", "noise"))
            state = s
        Pm = D["P"]
        tr = FL.run(D, sig, P=Pm)
        for t in tr:
            t["side"] = t.get("side") or t.get("rr")
        res["noise"][d] = tr
        ls = sorted((int(round(float(t["t_in"]) - D["t_open"])) - 1, t["rr"], "x") for t in rows if t["day"] == d)
        tl = FL.run(D, ls, P=Pm)
        for t in tl:
            t["side"] = t.get("side") or t.get("rr")
        res["lead"][d] = tl
    days = sorted(res["noise"]); exp = {d: bool(Ds[d]["dte0"]) for d in days}
    P(""); P(f"B  THE RECORDED DAYS PER SECOND: {len(days)} days ({days[0]} to {days[-1]}), {sum(exp.values())} expiry; halves of the days")
    for lab, sel in (("all days", lambda d: True), ("expiry days", lambda d: exp[d]), ("other days", lambda d: not exp[d])):
        dd = [d for d in days if sel(d)]
        P(f"  {lab} ({len(dd)})")
        N = {d: res["noise"][d] for d in dd}; L = {d: res["lead"][d] for d in dd}
        line(P, "  breakout alone", N)
        line(P, "  breakout, same-side rule", {d: same_side(t, "i_in") for d, t in N.items()})
        line(P, "  the leader's recorded entries (fastlab walk)", L)
        line(P, "  the leader, same-side rule", {d: same_side(t, "i_in") for d, t in L.items()})
        line(P, "  ONE ACCOUNT: leader first, breakout fills (both same-side)",
             {d: merge(same_side(L[d], "i_in"), same_side(N[d], "i_in"), "i_in", "i_out", 60) for d in dd})
    P("  day by day (breakout with the same-side rule | leader with the same-side rule | one account):")
    for d in days:
        n = same_side(res["noise"][d], "i_in"); l = same_side(res["lead"][d], "i_in"); m = merge(l, n, "i_in", "i_out", 60)
        P(f"    {d}{' EXPIRY' if exp[d] else '       '}  {dpct(n):+7.1f} ({len(n):2d} trades, {sum(t['ret'] <= 0 for t in n)} losing) | {dpct(l):+7.1f} ({len(l):2d}, {sum(t['ret'] <= 0 for t in l)}) | {dpct(m):+7.1f} ({len(m):2d}, {sum(t['ret'] <= 0 for t in m)})")
    pickle.dump(res, open(os.path.join(OUT, "pub2.pkl"), "wb"))


def main():
    lines = []
    def P(s=""):
        print(s, flush=True); lines.append(s)
    part_a(P); part_b(P)
    open(os.path.join(OUT, "pub2.txt"), "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    main()
