"""15 Dec 2026 (owner): filter B + rule G together, and a variant where the day's leader stands in while rule G silences the Leader.
Read-only; nothing in the system changes.    set APEX_PORT=8992 ; py -3.13 research/bg15dec/run.py   -> out/<name>.json, result.json

FILTER B  the Leader (ts_c20_9y) takes no trade when its option's implied volatility, one second before the signal, is under THR
          (the 15th percentile of the Leader's 36-day account trades, as in docs/138).
RULE G    (1) after a losing Leader trade the Leader takes no trade on that side for 60 minutes;
          (2) when one family loses twice running, every book rests 30 minutes.
STAND-IN  while rule G silences the Leader, the day's leader may trade for the account. Day's leader = the book outside the four
          with the highest paper profit so far today from trades it had finished by that moment, and in profit (docs/134).
          It is admitted as the engine admits an extra book (after the four on a tie, level rejection on).
          Readings, side by side: s1 during the Leader's 60-minute rest, either side; s2 same, only the side the Leader is resting;
          s3 also during the 30-minute rest of all books; s4 as s1 but the stand-in is the best of the Leader's sister books (c20_9...)."""
import json, os, pickle, sys, time
from bisect import bisect_left
import numpy as np
os.environ.setdefault("APEX_PORT", "8992")
HERE = os.path.dirname(os.path.abspath(__file__)); RES = os.path.dirname(HERE)
sys.path[:0] = [os.path.join(RES, "rule3_15dec")]
import r3kit as R
K, L, cond, fam = R.K, R.L, R.cond, R.fam
FE = pickle.load(open(os.path.join(RES, "greeks15dec", "feat.pkl"), "rb"))
LEAD = "ts_c20_9y"; FOUR = list(K.FOUR)
loss = lambda x: (x.get("pnl_rs") or 0) <= 0
_base, _ = R.run(None)
THR = float(np.percentile([FE[(d, x["src"], round(float(x["t_in"])))]["iv"] for d in K.DAYS for x in _base[d] if x["src"] == LEAD], 15))


class Board:
    def __init__(self, allb):
        tr = [(float(t["t_out"]), b, float(t["exit"]) / float(t["entry"])) for b, v in allb.items() if b not in FOUR for t in v["trades"]]
        tr.sort(); self.tr = tr; self.outs = [x[0] for x in tr]; self.cache = {}

    def leader(self, now, sisters=False):
        n = bisect_left(self.outs, now); k = (n, sisters)
        if k not in self.cache:
            g = {}
            for _, b, r in self.tr[:n]:
                if sisters and "c20_9" not in b:
                    continue
                g[b] = g.get(b, 1.0) * r
            best = max(g.items(), key=lambda kv: (kv[1], kv[0])) if g else None
            self.cache[k] = (best[0], 100 * (best[1] - 1)) if best and best[1] > 1.0 else None
        return self.cache[k]


def silent(trig, closed):
    """(sides the Leader is resting on, True when every book is resting) under rule G at this moment."""
    sides = {x["rr"] for x in closed if loss(x) and x["src"] == LEAD and trig < float(x["t_out"]) + 3600.0}
    allrest = len(closed) >= 2 and loss(closed[-1]) and loss(closed[-2]) and fam(closed[-1]["src"]) == fam(closed[-2]["src"]) and trig < float(closed[-1]["t_out"]) + 1800.0
    return sides, allrest


def day(d, B=False, G=False, stand=None):
    allb, _ = L.books_for(d, None); order = {n: i for i, n in enumerate(allb)}
    members = sorted(cond.active_entries(R.POOL, d, R.TODAY), key=lambda e: cond.priority_key(e, order))
    bd = Board(allb) if stand else None
    if stand:
        extra = [b for b in allb if b not in FOUR and (stand != "s4" and stand != "s4_always" or "c20_9" in b)]
        members = members + [{"book": b, "rule": None, "standing": "low", "ret_per_trade": 0.0, "from": d, "shadow": True, "tier": 1, "bench": False, "note": "stand-in"} for b in extra]
    bk = {m["book"]: {"trades": [dict(t) for t in allb[m["book"]]["trades"]]} for m in members if m["book"] in allb}
    base = cond.offline_admit("regime"); refused = []; picks = {}

    def admit(trig, m, t, closed, books):
        b = m["book"]; sides, allrest = silent(trig, closed) if G else (set(), False)
        if b in FOUR:
            msg = base(trig, m, t, closed, books)
            if msg:
                return msg
            why = None
            if G and allrest:
                why = "G: a family lost twice running, all rest 30 min"
            elif G and b == LEAD and t["rr"] in sides:
                why = "G: Leader rests 60 min on the side that lost"
            elif B and b == LEAD:
                f = FE.get((d, b, round(float(t["t_in"]))))
                if f and f["iv"] < THR:
                    why = "B: Leader, implied volatility under %.1f" % THR
            if why:
                refused.append({"day": d, "time": time.strftime("%H:%M", time.gmtime(float(trig) + 19800)), "book": b, "side": t["rr"],
                                "ret_pct": round(100.0 * (float(t["exit"]) / float(t["entry"]) - 1.0), 1), "rule": why})
            return why
        # a stand-in book
        if stand.endswith("always"):
            ok = True; when = "always"
        else:
            if G and allrest and stand != "s3":
                return "all rest"
            ok = bool(sides) and (stand != "s2" or t["rr"] in sides); when = "Leader resting on " + "/".join(sorted(sides))
            if stand == "s3" and allrest:
                ok = True; when = "all books resting"
        if not ok:
            return "the Leader is not silenced"
        ld = bd.leader(trig, sisters=stand.startswith("s4"))
        if not ld or ld[0] != b:
            return "not the day's leader now"
        msg = cond.regime_admit(d, m, t, closed=closed, now_s=float(trig), extra=(b,))
        if msg is None:
            picks[(b, t["t_in"])] = {"when": when, "paper_so_far_pct": round(ld[1], 1)}
        return msg
    r = R.AS.simulate_day(d, bk, members, order, reg=R.SR.REG, admit=admit, price_at=lambda held, when: L.price_at(d, held, when), bench={}, guards=cond.active_guards(R.POOL, d, R.TODAY))
    for x in r["trades"]:
        p = picks.get((x["src"], x["t_in"]))
        if p and x["src"] not in FOUR:
            x["_standin"] = p
    return r["trades"], refused


SCEN = [("four", "Today's four, nothing added", {}), ("B", "Filter B alone", {"B": True}), ("G", "Rule G alone", {"G": True}), ("BG", "Filter B + rule G", {"B": True, "G": True}),
        ("BG_s1", "B + G + the day's leader stands in while the Leader rests (either side)", {"B": True, "G": True, "stand": "s1"}),
        ("BG_s2", "Same, the stand-in only on the side the Leader is resting", {"B": True, "G": True, "stand": "s2"}),
        ("BG_s3", "Same as the first, also while all books rest 30 minutes", {"B": True, "G": True, "stand": "s3"}),
        ("BG_s4", "Stand-in is the best of the Leader's sister books", {"B": True, "G": True, "stand": "s4"}),
        ("G_s1", "Rule G + the day's leader stand-in, without filter B", {"G": True, "stand": "s1"}),
        ("BG_always", "Comparison: B + G with the day's leader allowed all day", {"B": True, "G": True, "stand": "s1_always"})]

if __name__ == "__main__":
    t0 = time.time(); out = {"thr": THR, "scen": {}}; os.makedirs(os.path.join(HERE, "out"), exist_ok=True); base = None
    key = lambda x: (x["src"], round(float(x["t_in"])))
    for nm, how, kw in SCEN:
        by, ref, st = {}, [], []
        for d in K.DAYS:
            by[d], r = day(d, **kw); ref += r
            st += [{"day": d, "book": x["src"], "side": x["rr"], "in": time.strftime("%H:%M", time.gmtime(float(x["t_in"]) + 19800)), "out": time.strftime("%H:%M", time.gmtime(float(x["t_out"]) + 19800)),
                    "ret_pct": round(100.0 * (float(x["exit"]) / float(x["entry"]) - 1.0), 1), **x["_standin"]} for x in by[d] if x.get("_standin")]
        sc = R.save(os.path.join(HERE, "out"), nm, by, how, ref); sc["standins"] = st
        if base is None:
            base = (by, sc)
        ch = [d for d in K.DAYS if {key(x) for x in by[d]} != {key(x) for x in base[0][d]}]
        pct = lambda s, d: next(r for r in s["day_by_day"] if r["day"] == d)["day_pct"]
        sc["days_changed"] = len(ch); sc["days_better"] = sum(pct(sc, d) > pct(base[1], d) for d in ch); sc["days_worse"] = sum(pct(sc, d) < pct(base[1], d) for d in ch)
        json.dump(sc, open(os.path.join(HERE, "out", nm + ".json"), "w", encoding="utf-8"), indent=1, default=str)
        a = sc["all36"]; out["scen"][nm] = {"how": how, **{k: sc[k] for k in ("all36", "live10", "first18", "last18", "no_big_days", "real_costs", "real_costs_live10")},
                                            "refused": [sum(r["ret_pct"] <= 0 for r in ref), sum(0 < r["ret_pct"] < 20 for r in ref), sum(r["ret_pct"] >= 20 for r in ref)],
                                            "standins": [len(st), sum(s["ret_pct"] <= 0 for s in st), sum(s["ret_pct"] >= 20 for s in st)], "days": [sc["days_better"], sc["days_worse"], 36 - len(ch)]}
        print(f"{nm:10s} L{a['lost']:3d}/{a['trades']:3d} {a['end_rs']/1e7:8.2f}cr live {sc['live10']['end_rs']:>9,d} ({sc['live10']['lost']}/{sc['live10']['trades']}) f18 {sc['first18']['end_rs']/1e5:6.1f}L l18 {sc['last18']['end_rs']/1e7:5.2f}cr nobig {sc['no_big_days']['end_rs']/1e7:5.2f}cr costs {sc['real_costs']['end_rs']/1e7:4.2f}cr fall {a['deepest_fall_pct']:.0f} worst {a['worst_day_pct']:.0f} | refused L/W/big {out['scen'][nm]['refused']} | stand-ins n/lost/big {out['scen'][nm]['standins']} | days +{sc['days_better']} -{sc['days_worse']} [{time.time()-t0:.0f}s]", flush=True)
    json.dump(out, open(os.path.join(HERE, "result.json"), "w"), indent=1)
    print("THR", THR)
