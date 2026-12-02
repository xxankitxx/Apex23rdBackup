"""1 Dec (late night), unasked: the add-a-fourth-book test again, now that the account is different. The first run
(addbook.py) found no fourth book for the c20_9y-led account. Two things have changed since: the leader is
ts_c20_9y with the same-side rule (the account is idle more: 163 trades, not 192), and the same-side rule itself
may turn a middling book into a useful one. So: every other book, with the same-side rule applied to ITS OWN
trades (a filter on its recorded sequence), added as the fourth book. Marks and the luck check as in addbook.py.

    py -3.13 research/winners/addbook2.py            -> out/addbook2.txt"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import addbook as AB                                                      # noqa: E402
from apex.engine import conductor as cond                                 # noqa: E402

cond.SAME_SIDE_FROM = "2026-10-01"                                        # the leader's rule on every day (this process only)
AB.THREE = (cond.REGIME_V4_LEAD, "spot_orb45", "apex_edge")


def same_side(tr):
    out, last = [], None
    for t in sorted(tr, key=lambda t: float(t.get("trigger_t") or t.get("t_in") or 0)):
        if last is not None and float(last["ret_pct"]) <= 0 and last.get("rr") == t.get("rr"):
            continue
        out.append(t); last = t
    return out


def prep(days):
    return {d: {b: ({"trades": same_side(v["trades"])} if b not in AB.THREE else v) for b, v in books.items()} for d, books in days.items()}


def main():
    lines = []
    def P(s=""):
        print(s); lines.append(s)
    rep, live = prep(AB.load("replay")), prep(AB.load("live"))
    cands = sorted({x for b in rep.values() for x in b} - set(AB.THREE) - {"c20_9y"})
    b_rep, s_rep = AB.study(rep, cands, "add"); b_live, s_live = AB.study(live, cands, "add")
    P(f"the account (ts_c20_9y with the same-side rule, opening-range, pullback): replay {sum(v['ret_day_pct'] for v in b_rep.values()):+.1f} on {len(rep)} days "
      f"({sum(v['n'] for v in b_rep.values())} trades), live {sum(v['ret_day_pct'] for v in b_live.values()):+.1f} on {len(live)} days")
    P("  fourth book (its own same-side rule on)  | REPLAY change  1st half  2nd half  days up/dn  worst day  took won  their sum | LIVE days change 1st half 2nd half took won")
    rows = []
    for x in cands:
        if x not in s_rep:
            continue
        a = AB.summ(s_rep[x]); l = AB.summ(s_live[x]) if x in s_live else None
        ok = a["ch1"] > 0 and a["ch2"] > 0 and l is not None and l["ch"] > 0
        strong = ok and l["ch1"] > 0 and l["ch2"] > 0
        rows.append((a["ch"], x, a, l, ok, strong))
    rows.sort(reverse=True)
    for ch, x, a, l, ok, strong in rows:
        r = s_rep[x]
        s = f"  {x:40s} | {a['ch']:+8.1f}     {a['ch1']:+7.1f}   {a['ch2']:+7.1f}     {a['up']:2d}/{a['dn']:2d}     {a['worst']:+7.1f}   {r['took']:3d} {r['took_won']:3d}  {r['took_sum']:+8.1f} | "
        if l is not None:
            q = s_live[x]
            s += f"{len(q['days']):3d} {l['ch']:+7.1f} {l['ch1']:+7.1f} {l['ch2']:+7.1f}  {q['took']:3d} {q['took_won']:3d}"
        P(s + ("   <== adds in all four halves" if strong else "   <- both replay halves and live" if ok else ""))
    both = sum(1 for _c, _x, a, *_r in rows if a["ch1"] > 0 and a["ch2"] > 0)
    P(f"  {len(rows)} candidates: {both} add in both replay halves; {sum(o for *_x, o, _s in rows)} of those also add live; {sum(s for *_x, s in rows)} add in all four halves")
    sh = AB.shuffle_pass(rep, [x for _c, x, *_r in rows], rounds=10)
    P(f"  luck check: with each candidate's days dealt to other days, {min(sh)} to {max(sh)} candidates (middle {sorted(sh)[len(sh) // 2]}) add in both replay halves, against {both} as recorded")
    open(os.path.join(AB.OUT, "addbook2.txt"), "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    main()
