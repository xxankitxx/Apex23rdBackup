"""1 Dec (night), owner: "Have you verified how the probability calculations were correct/incorrect? What probability
trades always have won? Mention such things when giving a trade."

Every number the system states at an entry, set against what the trade then did:
  conviction.score (0-100) and its tier        the entry card's score
  conviction.p_10 / p_20 / p_30                the reach card: chance the option reaches +10/+20/+30 % before its stop
  heuristic_target_scores 10/20/30             the older target scores
  fc.pT, fc.pA, fc.edge, fc.admit              the forecast brain: chance of the target first, of the stop first
  advisors                                     how many of the advisors said no
Outcome: won (ret > 0), reached +10/+20/+30 % (best bid seen), mean result.
Trades: c20_9y, ts_c20_9y, apex_edge, spot_orb45 and the account, the replay of 26 days and the live record apart.

    py -3.13 research/losers/prob.py            -> out/prob.txt, out/prob.pkl"""
import glob
import json
import os
import pickle
import sys

import numpy as np

ROOT = r"D:\ApexOptions"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
BOOKS = ("c20_9y", "ts_c20_9y", "apex_edge", "spot_orb45", "conductor")


def rows():
    R = json.load(open(os.path.join(ROOT, "research", "first_passage", "out", "night_report.json"), encoding="utf-8"))
    src = [("replay", d, os.path.join(ROOT, "data", "replay", "batch", f"today28_{d}", "paper", f"{d}.json"))
           for d in sorted(R["days"]) if d != "2026-10-19"]
    src += [("live", os.path.basename(p)[:10], p) for p in sorted(glob.glob(os.path.join(ROOT, "data", "paper", "2026-1?-??.json")))]
    out = []
    for kind, d, p in src:
        try:
            J = json.load(open(p, encoding="utf-8"))
        except (OSError, ValueError):
            continue
        for b in BOOKS:
            for t in (J.get(b) or {}).get("trades") or []:
                if t.get("exit") is None or t.get("ret_pct") is None or not t.get("entry"):
                    continue
                cv = t.get("conviction") or {}; fc = t.get("fc") or {}; h = cv.get("heuristic_target_scores") or {}
                adv = t.get("advisors") or {}
                peak = 100.0 * (float(t["peak_bid"]) / float(t["entry"]) - 1.0) if t.get("peak_bid") else None
                out.append(dict(kind=kind, day=d, book=b, ret=float(t["ret_pct"]), peak=peak, time=t.get("time_in"), rr=t.get("rr"),
                                expiry_day=str(t.get("expiry")) == d,
                                score=cv.get("score"), tier=cv.get("tier"), status=cv.get("probability_status"),
                                p10=cv.get("p_10"), p20=cv.get("p_20"), p30=cv.get("p_30"),
                                h10=h.get("10"), h20=h.get("20"), h30=h.get("30"),
                                pT=fc.get("pT"), pA=fc.get("pA"), edge=fc.get("edge"), admit=fc.get("admit"),
                                noes=sum(1 for v in adv.values() if isinstance(v, dict) and v.get("veto")) if adv else None))
    return out


def band_table(P, T, key, edges, title, reach=None, scale=1.0):
    """stated number in bands -> what happened. reach: the % the number claims the option reaches (calibration)."""
    T = [t for t in T if t.get(key) is not None]
    if len(T) < 8:
        return
    P(f"    {title}  ({len(T)} trades)")
    for lo, hi in zip(edges[:-1], edges[1:]):
        g = [t for t in T if lo <= float(t[key]) * scale < hi]
        if not g:
            continue
        r = np.array([t["ret"] for t in g]); st = np.mean([float(t[key]) * scale for t in g])
        s = f"      stated {lo:5.0f} to {hi:5.0f} (mean {st:5.1f}): {len(g):4d} trades, won {int((r > 0).sum()):4d} = {100 * (r > 0).mean():5.1f} %, mean result {r.mean():+6.2f} %"
        if reach is not None:
            pk = [t["peak"] for t in g if t["peak"] is not None]
            if pk:
                got = 100.0 * np.mean([x >= reach for x in pk])
                s += f"; reached +{reach} %: {got:5.1f} % of them (stated {st:5.1f}, gap {got - st:+6.1f})"
        P(s)


def main():
    T = rows(); lines = []
    def P(s=""):
        print(s); lines.append(s)
    pickle.dump(T, open(os.path.join(OUT, "prob.pkl"), "wb"))
    for kind in ("replay", "live"):
        for book in BOOKS:
            G = [t for t in T if t["kind"] == kind and t["book"] == book]
            if not G:
                continue
            r = np.array([t["ret"] for t in G])
            P(f"{kind.upper()} {book}: {len(G)} trades on {len({t['day'] for t in G})} days, won {100 * (r > 0).mean():.1f} %, mean {r.mean():+.2f} %; "
              f"with a score {sum(t['score'] is not None for t in G)}, with a reach card {sum(t['p20'] is not None for t in G)}, with the forecast brain {sum(t['pT'] is not None for t in G)}")
            band_table(P, G, "score", [0, 40, 50, 60, 70, 80, 101], "conviction score")
            tiers = sorted({t["tier"] for t in G if t["tier"]})
            for tr in tiers:
                g = np.array([t["ret"] for t in G if t["tier"] == tr])
                P(f"      tier {tr:18s}: {len(g):4d} trades, won {100 * (g > 0).mean():5.1f} %, mean {g.mean():+6.2f} %")
            for k, n in (("p10", 10), ("p20", 20), ("p30", 30)):
                band_table(P, G, k, [0, 20, 30, 40, 50, 60, 70, 80, 101], f"reach card: chance of +{n} % before the stop", reach=n)
            for k, n in (("h10", 10), ("h20", 20), ("h30", 30)):
                band_table(P, G, k, [0, 20, 40, 60, 80, 101], f"target score {n}", reach=n)
            band_table(P, G, "pT", [0, 40, 45, 50, 55, 60, 101], "forecast brain: chance the target comes first (x100)", scale=100.0)
            band_table(P, G, "edge", [-100, -5, 0, 5, 10, 100], "forecast brain: edge (x100)", scale=100.0)
            band_table(P, G, "noes", [0, 1, 2, 3, 4, 20], "advisors saying no")
            P("")
    open(os.path.join(OUT, "prob.txt"), "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    main()
