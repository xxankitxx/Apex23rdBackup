"""1 Dec (late night), loop 7: with the same-side rule already applied, what does the day's own record say about the
NEXT trade? Earlier year only (never tuned on): c20_9x and c20_9y_st15 normal days, expiry_real. Buckets fixed before
any result. Each bucket: trades, share won, mean, and the mean in each half of the days.

    py -3.13 research/losers/loop5.py            -> out/loop5.txt"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import loop3 as L3                                                        # noqa: E402


def facts(t, taken):
    """bucket labels for trade t given the trades taken before it today"""
    n = len(taken); f = {}
    f["trade number"] = str(n + 1) if n < 5 else "6+" if n >= 5 else ""
    if n == 4:
        f["trade number"] = "5"
    last = taken[-1] if taken else None
    f["after"] = "first trade" if last is None else ("a winner" if last["ret"] > 0 else "a loser") + (", same side" if last["side"] == t["side"] else ", other side")
    k = 0
    for p in reversed(taken):
        if p["ret"] <= 0:
            k += 1
        else:
            break
    f["losers running"] = str(min(k, 3)) + ("+" if k >= 3 else "")
    c = 1.0
    for p in taken:
        c *= 1 + p["ret"] / 100.0
    d = 100 * (c - 1)
    f["day so far"] = ("first trade" if n == 0 else "down 20 % or more" if d <= -20 else "down 5 to 20 %" if d <= -5 else
                       "flat (-5 to +5 %)" if d < 5 else "up 5 to 20 %" if d < 20 else "up 20 % or more")
    if last is not None:
        gap = (t["i_in"] - last["i_out"]) / 60.0
        f["minutes since the last exit"] = "under 5" if gap < 5 else "5 to 15" if gap < 15 else "15 to 45" if gap < 45 else "45 or more"
        f["last trade's size"] = ("won 20 % or more" if last["ret"] >= 20 else "won under 20 %" if last["ret"] > 0 else
                                  "lost under 8 %" if last["ret"] > -8 else "lost 8 % or more")
    hr = 9.25 + t["i_in"] / 3600.0
    f["clock"] = "before 10:30" if hr < 10.5 else "10:30 to 12:30" if hr < 12.5 else "12:30 to 14:00" if hr < 14 else "after 14:00"
    sides = [p["side"] for p in taken]
    f["wins today on this side"] = str(min(2, sum(1 for p in taken if p["side"] == t["side"] and p["ret"] > 0)))
    return f


def main():
    lines = []
    def P(s=""):
        print(s); lines.append(s)
    for k, by in L3.year_sets().items():
        days = sorted(by); first = set(days[: len(days) // 2])
        B = {}
        for d in days:
            taken, seen = [], []
            for t in by[d]:
                if not L3.r_live(t, taken, seen):
                    for a, b in facts(t, taken).items():
                        B.setdefault(a, {}).setdefault(b, []).append((t["ret"], d in first))
                    taken.append(t)
                seen.append(t)
        P(""); P(f"{k} (same-side rule applied): {len(days)} days")
        for a, bb in B.items():
            P(f"  {a}")
            for b in sorted(bb):
                r = np.array([x[0] for x in bb[b]]); h = np.array([x[1] for x in bb[b]])
                m1 = r[h].mean() if h.any() else float('nan'); m2 = r[~h].mean() if (~h).any() else float('nan')
                P(f"    {b:28s} {len(r):4d} trades, won {100 * (r > 0).mean():3.0f} %, mean {r.mean():+6.2f} %, sum {r.sum():+8.1f}   halves {m1:+6.2f} / {m2:+6.2f}"
                  + ("   <- minus in both halves" if m1 < 0 and m2 < 0 and len(r) >= 15 else ""))
    open(os.path.join(L3.OUT, "loop5.txt"), "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    main()
