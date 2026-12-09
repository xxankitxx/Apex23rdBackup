"""The counted record behind the "conditions for this trade" line on the trade card (3 Dec 2026):
data/learning/conditions.json.

On every recorded session the leader (c20_9y) is stepped through the tape (apex.fastlab) and, for each of its trades,
the five readings of apex/engine/conditions.py are taken every second from 60 seconds after the entry (rows <= i only).
For the FIRST second a trade reads AGAINST, and the first it reads IN FAVOUR:
  lost    the trade ended at or under its entry
  after   what the option's bid still did from that second to the trade's own exit, in % of the entry price
  fell    that change was negative
In-sample; the readings and their levels were written before this was run and nothing was tuned on it. The leader's
trades only.

    py -3.13 research/conductor/conditions.py          prints the table, writes the file"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import numpy as np                                                         # noqa: E402
from apex import fastlab as FL, fsutil                                     # noqa: E402
from apex.engine import conditions as CN                                   # noqa: E402

BOOK = "c20_9y"
START_S = 60


def one(day):
    D = FL.load_day(day)
    if D is None:
        return day, None
    L = FL.live_day(D)
    out = []
    for t in FL.play(D, L, BOOK):
        j = L.col.get((int(t["K"]), t["side"]))
        if j is None:
            continue
        e, i0, i1 = float(t["e"]), int(t["i_in"]), int(t["i_out"])
        rec = {"ret": float(t["ret"])}
        memo = {}
        for i in range(i0 + START_S, i1):
            r = CN.read(i, L, t["side"], memo)
            if r is None or r["state"] == "MIXED" or r["state"] in rec:
                continue
            b = L.bid[i + 1, j]
            if not np.isfinite(b) or L.age[i + 1, j] >= 9e9:
                continue
            rec[r["state"]] = float(t["ret"]) - 100.0 * (float(b) / e - 1.0)
            if "AGAINST" in rec and "FAVOUR" in rec:
                break
        out.append(rec)
    return day, out


def main():
    from concurrent.futures import ProcessPoolExecutor
    days = FL.days()
    with ProcessPoolExecutor(max_workers=max(1, min(6, (os.cpu_count() or 4) - 2))) as ex:
        R = {d: v for d, v in ex.map(one, days) if v is not None}
    T = [t for d in sorted(R) for t in R[d]]
    states = {}
    for s in ("AGAINST", "FAVOUR"):
        S = [t for t in T if s in t]
        states[s] = {"n": len(S), "lost": sum(t["ret"] <= 0 for t in S), "after": float(sum(t[s] for t in S)),
                     "fell": sum(t[s] < 0 for t in S)}
    rec = {"book": BOOK, "n_days": len(R), "from": min(R), "to": max(R), "n_trades": len(T),
           "all_lost_pct": round(100.0 * sum(t["ret"] <= 0 for t in T) / max(len(T), 1)), "states": states,
           "note": "in-sample; first second a trade showed the state; after = bid change to the trade's own exit, % of entry"}
    print(f"{len(R)} days, {len(T)} trades of {BOOK}, {rec['all_lost_pct']} % ended as losers")
    for s, c in states.items():
        if c["n"]:
            print(f"  {s:8s} {c['n']:4d} trades, {100 * c['lost'] / c['n']:.0f} % lost, still to come {c['after'] / c['n']:+.1f} %, fell further {100 * c['fell'] / c['n']:.0f} %")
    tmp = CN.PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(rec, fh, indent=1)
    fsutil.replace(tmp, CN.PATH)
    print("wrote", CN.PATH)


if __name__ == "__main__":
    main()
