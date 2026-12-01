"""1 Dec (owner: "change the spot_orb45's stop from -20% to 10% and then tell me how would it have performed").

No replay. Each recorded opening-range trade is walked over the recorded option quotes (apex.fastlab, one row a
second): out at the first second the option's mid is STOP % under the entry, sold at the bid one second later. The
account (the V4 pool: c20_9y + spot_orb45 + apex_edge) is then recomputed with apex/conductor/account_sim, through
the engine's own admission rule.

What this cannot see: a trade stopped earlier leaves the opening-range BOOK flat earlier, and the book might then
have taken a break in the other direction that it missed while it was still holding. Only a replay shows that.
1 Dec has no quote arrays yet: its one trade ran to -20.2 %, so it is taken as stopped at -(STOP + 0.2) %.

    py -3.13 research/winners/orb_stop.py            -> out/orb_stop.txt"""
import copy
import json
import os
import sys

import numpy as np

ROOT = r"D:\ApexOptions"
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from apex import fastlab as FL                                            # noqa: E402
from apex.conductor import account_sim as AS                              # noqa: E402
from apex.engine import conductor as cond                                 # noqa: E402
import pools                                                              # noqa: E402  (sets today's rule on every day)

OUT = pools.OUT
MEM = [pools.C, pools.O, pools.E]
_D = {}


def day_arrays(day):
    if day not in _D:
        try:
            _D[day] = FL.load_day(day)
        except Exception:
            _D[day] = None
    return _D[day]


def stopped(day, t, stop):
    """the trade with a premium stop of `stop` %; (trade, changed, how)."""
    if float(t["ret_pct"]) > -stop and (t.get("worst_pts") is None or float(t["worst_pts"]) > -stop / 100.0 * t["entry"]):
        return t, False, "never that low"
    D = day_arrays(day)
    u = dict(t)
    if D is None:
        if float(t["ret_pct"]) <= -stop:                                   # it went through the level: stopped there
            r = -(stop + 0.2)
            u.update(exit=round(t["entry"] * (1 + r / 100.0), 2), ret_pct=r, pnl_rs=round(t["entry"] * r / 100.0 * t["qty"], 2),
                     reason=f"STOP (premium stop {stop:.0f} %, no quotes: assumed)")
            return u, True, "assumed"
        return t, False, "no quotes"
    i, io = int(round(t["t_in"] - D["t_open"])), int(round(t["t_out"] - D["t_open"]))
    k = int(np.argmin(np.abs(D["K"] - float(t["strike"])))); c = 0 if t["rr"] == "CE" else 1
    q = D["opt"][:, k, c].astype(float)
    mid = 0.5 * (q[i + 1: io, 0] + q[i + 1: io, 1])
    with np.errstate(invalid="ignore"):
        hit = np.flatnonzero(mid <= float(t["entry"]) * (1 - stop / 100.0))
    if not len(hit):
        return t, False, "mid never that low"
    j = i + 1 + int(hit[0]) + 1
    while j < io and not np.isfinite(q[j, 0]):
        j += 1
    if j >= io or not np.isfinite(q[j, 0]):
        return t, False, "no bid"
    px = float(q[j, 0])
    u.update(exit=px, t_out=float(D["t_open"] + j), time_out=FL.hm(j) + f":{j % 60:02d}",
             ret_pct=round(100 * (px / t["entry"] - 1), 3), pnl_rs=round((px - t["entry"]) * t["qty"], 2),
             reason=f"STOP (premium stop {stop:.0f} %, applied offline)")
    return u, True, "quotes"


def account(days, stop, changes=None):
    out = {}
    for d, books in days.items():
        b = copy.deepcopy(books)
        if stop is not None:
            for n, t in enumerate(b.get("spot_orb45", {}).get("trades", [])):
                u, ch, how = stopped(d, t, stop)
                if ch:
                    b["spot_orb45"]["trades"][n] = u
                    if changes is not None:
                        changes.append((d, t["time_in"], t["rr"], float(t["ret_pct"]), float(u["ret_pct"]), how))
        order = {m["book"]: i for i, m in enumerate(MEM)}
        acc = AS.simulate_day(d, b, MEM, order, admit=lambda trig, m, tt, closed, bk, d=d: cond.regime_admit(d, m, tt, closed=closed, now_s=trig))
        orb = 1.0
        for t in b.get("spot_orb45", {}).get("trades", []):
            orb *= 1.0 + float(t["ret_pct"]) / 100.0
        out[d] = (acc["ret_day_pct"], 100.0 * (orb - 1.0), acc["n"])
    return out


def main():
    lines = []
    def P(s=""):
        print(s); lines.append(s)
    rep, live = pools.load("replay"), pools.load("live")
    all28 = dict(rep, **{d: live[d] for d in live if d > max(rep)})
    for title, days in (("ALL 28 DAYS (replay to 27 Nov, live record for 30 Nov and 1 Dec)", all28),
                        ("LIVE RECORD, 17 days (real fills)", live)):
        P(title)
        base = account(days, None)
        for stop in (20.0, 15.0, 12.0, 10.0, 8.0):
            ch = []
            r = base if stop == 20.0 else account(days, stop, ch)
            a = [v[0] for v in r.values()]; o = [v[1] for v in r.values()]
            cut_w = [c for c in ch if c[3] > 0]; cut_l = [c for c in ch if c[3] <= 0]
            P(f"  stop -{stop:.0f} %: ACCOUNT day sum {sum(a):+8.1f}, up {sum(x > 0 for x in a)} down {sum(x < 0 for x in a)}, worst {min(a):+.1f}; "
              f"opening-range BOOK alone {sum(o):+7.1f}, up {sum(x > 0 for x in o)} down {sum(x < 0 for x in o)}, worst {min(o):+.1f}"
              + ("" if stop == 20.0 else f"; trades changed {len(ch)}: winners turned into stops {len(cut_w)} "
                 f"(they had made {sum(c[3] for c in cut_w):+.1f}, now {sum(c[4] for c in cut_w):+.1f}), losers cut shorter {len(cut_l)} "
                 f"({sum(c[3] for c in cut_l):+.1f} -> {sum(c[4] for c in cut_l):+.1f})"))
            if stop == 10.0:
                keep = (r, ch)
        r10, ch = keep
        P("  trades the -10 % stop changes:")
        for d, tm, rr, was, now, how in ch:
            P(f"    {d} {tm} {rr}: was {was:+6.1f} %, becomes {now:+6.1f} %  ({how})")
        P("  day by day, account: stop -20 % | stop -10 %")
        for d in days:
            if abs(base[d][0] - r10[d][0]) > 0.05:
                P(f"    {d}: {base[d][0]:+7.1f} | {r10[d][0]:+7.1f}   ({r10[d][0] - base[d][0]:+.1f})")
        P("")
    open(os.path.join(OUT, "orb_stop.txt"), "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    main()
