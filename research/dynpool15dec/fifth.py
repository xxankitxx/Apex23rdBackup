"""15 Dec 2026 (owner): today's four stay the live conductor all day. ONE shadow book, the day's top leader, can be
added as the fifth book once it has completed a trade and posted the highest profit of the shadow books. The pool is
never changed while the account holds a trade: the fifth book is re-evaluated only after exits.
Rs 1,00,000, all-in, carried trade to trade and day to day. Offline, the engine's own account simulator.
    py -3.13 research/dynpool15dec/fifth.py

Leader at a moment = the book with the highest profit so far that day from trades it had FINISHED before that moment,
each book trading alone on paper. The fifth book is admitted the way the engine admits an extra book to a shadow
account (conductor.regime_admit extra=): after the four on a same-second tie, level rejection on, no same-side rule.
Versions: when the fifth is chosen (exit = at each exit of the account, kept until the next exit; before the account's
first trade of the day it is the leader of the moment / flat = the leader of the moment whenever no trade is held) and
who can be it (shadow = the best shadow book in profit / overall = only when it also beats each of the four's own
paper profit so far)."""
import copy, json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path[:0] = [os.path.join(ROOT, "conductors13dec"), os.path.join(ROOT, "winners"), os.path.dirname(ROOT)]
import common as C                          # noqa: E402
import system_report as SR                  # noqa: E402
from apex.engine import conductor as cond   # noqa: E402
from run import Board, day_trades, trig, FOUR, DAYS, LIVE, NOBIG     # noqa: E402  (run.py runs nothing on import)

EPS = 1e-6


def leader(bd, at, scope):
    st = bd.standings(at)
    sh = next((r for r in st if r[1] not in FOUR), None)
    if sh is None or sh[0] <= 0:
        return None
    if scope == "overall" and st[0][1] in FOUR:
        return None
    return sh[1]


def ever(bd, scope):
    return sorted({b for o in bd.outs for b in [leader(bd, o + EPS, scope)] if b})


def run_day(d, bd, timing, scope):
    D = C.load()[d]["books"]
    names = FOUR + [b for b in ever(bd, scope) if b in D]
    bk = {n: {"trades": copy.deepcopy(D[n])} for n in names if n in D}
    picks = []

    def admit(tg, m, t, closed, books):
        b = m["book"]
        if b in FOUR:
            return cond.regime_admit(d, m, t, closed=closed, now_s=tg)
        at = tg if (timing == "flat" or not closed) else max(float(x["t_out"]) for x in closed) + EPS
        cand = leader(bd, at, scope)
        if b != cand:
            return "not the fifth book now"
        msg = cond.regime_admit(d, m, t, closed=closed, now_s=tg, extra=(b,))
        if msg is None:
            picks.append(b)
        return msg
    mem = [{"book": n, "tier": 1} for n in names if n in bk]
    tr = SR.AS.simulate_day(d, bk, mem, {n: i for i, n in enumerate(names)}, reg=SR.REG, admit=admit)["trades"]
    return tr


def summ(by, dl):
    s, rows = C.walk(by, dlist=dl)
    return {"end_rs": round(s["end_rs"]), "trades": s["trades"], "lost": s["lost"], "won": s["won"], "up_days": s["up_days"],
            "down_days": s["down_days"], "worst_day_pct": round(s["worst_day_pct"], 1), "max_dd_pct": round(s["max_drawdown_pct"], 1),
            "per_day_pct": {d: round(v, 2) for d, v in s["per_day_pct"].items()}}, rows


def main():
    t0 = time.time(); cond.SAME_SIDE_FROM = "2026-10-01"
    BD = {d: Board(day_trades(d)) for d in DAYS}
    base = {d: C.account_trades(d, FOUR) for d in DAYS}
    f = {"all36": summ(base, DAYS)[0], "live10": summ(base, LIVE)[0], "no2big": summ(base, NOBIG)[0]}
    out = {"note": __doc__, "days": DAYS, "live_days": LIVE, "src": {d: C.load()[d]["src"] for d in DAYS}, "four": f, "versions": {}}
    c9 = {d: C.book_trades(d, "c20_9y") for d in DAYS}
    out["c20_9y"] = {"all36": summ(c9, DAYS)[0], "live10": summ(c9, LIVE)[0], "no2big": summ(c9, NOBIG)[0]}
    key = lambda ts: [(t.get("src"), t["t_in"]) for t in ts]
    print("four", f["all36"]["end_rs"], f["all36"]["trades"], f["all36"]["lost"], "| live", f["live10"]["end_rs"], flush=True)
    for timing in ("exit", "flat"):
        for scope in ("shadow", "overall"):
            name = f"{timing}_{scope}"
            by = {d: run_day(d, BD[d], timing, scope) for d in DAYS}
            a, rows = summ(by, DAYS); l, _ = summ(by, LIVE); n, _ = summ(by, NOBIG)
            flat = [t for d in DAYS for t in by[d]]; assert len(flat) == len(rows)
            fifth = {}; ledger = []; f5 = [0, 0, 0.0]
            for t, r in zip(flat, rows):
                is5 = t["src"] not in FOUR
                if is5:
                    m = fifth.setdefault(t["src"], [0, 0, 0.0]); m[0] += 1; m[1] += r["pnl_rs"] <= 0; m[2] += r["pnl_rs"]
                    f5[0] += 1; f5[1] += r["pnl_rs"] <= 0; f5[2] += r["pnl_rs"]
                ledger.append({"day": r["day"], "in": t.get("time_in"), "out": t.get("time_out"), "book": t["src"], "fifth": is5, "side": t.get("rr"),
                               "ret_pct": round(float(t["ret_pct"]), 2), "lots": r["lots"], "pnl_rs": round(r["pnl_rs"]), "capital_after": round(r["capital_after"])})
            days = {}
            for d in DAYS:
                kb, kn = set(key(base[d])), set(key(by[d]))
                x5 = [t for t in by[d] if t["src"] not in FOUR]
                days[d] = {"day_pct": a["per_day_pct"][d], "four_pct": f["all36"]["per_day_pct"][d], "trades": len(by[d]), "four_trades": len(base[d]),
                           "fifth_trades": len(x5), "fifth_lost": sum(float(t["ret_pct"]) <= 0 for t in x5),
                           "fifth_books": sorted({t["src"] for t in x5}), "four_trades_missed": len(kb - kn),
                           "fifth_rets": [round(float(t["ret_pct"]), 1) for t in x5]}
            r5 = [float(t["ret_pct"]) for t in flat if t["src"] not in FOUR]
            out["versions"][name] = {"all36": a, "live10": l, "no2big": n, "fifth_total": f5, "fifth_books": dict(sorted(fifth.items(), key=lambda kv: -kv[1][0])),
                                     "fifth_mean_ret": round(sum(r5) / len(r5), 2) if r5 else None, "days": days, "ledger": ledger,
                                     "four_trades_missed": sum(v["four_trades_missed"] for v in days.values()),
                                     "days_with_fifth": sum(v["fifth_trades"] > 0 for v in days.values()),
                                     "days_better": sum(v["day_pct"] > v["four_pct"] + 1e-9 for v in days.values()),
                                     "days_worse": sum(v["day_pct"] < v["four_pct"] - 1e-9 for v in days.values())}
            v = out["versions"][name]
            print(f"{name:14s} {a['end_rs']:>14,d} {a['trades']:4d} L{a['lost']:3d} dd {a['max_dd_pct']:6.1f} | live {l['end_rs']:>9,d} {l['trades']:3d} L{l['lost']:3d} | no2big {n['end_rs']:>11,d} "
                  f"| fifth {f5[0]} trades L{f5[1]} mean {v['fifth_mean_ret']} | four's trades missed {v['four_trades_missed']} | days better {v['days_better']} worse {v['days_worse']}", flush=True)
    out["run_seconds"] = round(time.time() - t0)
    json.dump(out, open(os.path.join(HERE, "fifth_result.json"), "w"), indent=1, default=str)
    print("done", out["run_seconds"], "s")


if __name__ == "__main__":
    main()
