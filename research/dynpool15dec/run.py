"""15 Dec 2026 (owner): the account starts each day at 9:15 as the original conductor (today's four, live rules) and,
as and when the day's leader books appear, the live pool becomes the top 5 leader books of that day, changing through
the day. Next day starts again with the original conductor. Rs 1,00,000, all-in, carried trade to trade and day to day.

Read-only on research/conductors13dec (trades_full.pkl, common.py). No replay, no engine. One process.
    py -3.13 research/dynpool15dec/run.py

"Leader" at a moment = rank by profit so far that day from the book's trades that had ENDED before that moment (each
book trading alone on paper from the same start). Open trades are not marked: the trade table holds entries and exits
only. Everything used at a moment was known at that moment.

Versions (the switch moment T of a day):
  A  T = the first moment 5 books have a finished trade; after T the pool is the top 5 by profit so far (main)
  B  T = the first moment 5 books are in profit; after T the pool is the top 5 among books in profit (fewer if fewer)
  C  T = the first finished trade of the day; after T the pool is the top (up to) 5
Before T the account is exactly the original conductor (C.account_trades of today's four); a trade it holds at T is
kept to its own exit. After T: one trade at a time, the first signal from a pool book takes the money, a same-second
tie goes to the higher-ranked book, the trade is held to the book's own exit.
Each version is run plain and with the account's own admission rule in the top-5 phase ("rules": conductor.regime_admit
with the pool's best non-four book in the leader's place, as the engine's shadow accounts do)."""
import json, os, sys, time
from bisect import bisect_left
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path[:0] = [os.path.join(ROOT, "conductors13dec"), os.path.join(ROOT, "winners"), os.path.dirname(ROOT)]
import common as C                      # noqa: E402
from apex.engine import conductor as cond   # noqa: E402

FOUR = ["ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk"]
DAYS, LIVE, BOOKS = C.days(), C.live_days(), C.books()
BIG = ("2026-10-27", "2026-11-17"); NOBIG = [d for d in DAYS if d not in BIG]
K = 5


def trig(t):
    return float(t.get("trigger_t") or t.get("t_in"))


def day_trades(d):
    out = []
    for b in BOOKS:
        for t in C.book_trades(d, b):
            u = dict(t); u["book"] = b; u["src"] = b; u["_tr"] = trig(t); u["_out"] = float(t["t_out"])
            out.append(u)
    out.sort(key=lambda u: (u["_tr"], u["book"]))
    return out


class Board:
    def __init__(self, trades):
        self.closed = sorted(trades, key=lambda u: u["_out"]); self.outs = [u["_out"] for u in self.closed]; self.cache = {}

    def standings(self, now):
        n = bisect_left(self.outs, now)              # ended strictly before now
        if n not in self.cache:
            g, cnt = {}, {}
            for u in self.closed[:n]:
                g[u["book"]] = g.get(u["book"], 1.0) * (1.0 + float(u["ret_pct"]) / 100.0); cnt[u["book"]] = cnt.get(u["book"], 0) + 1
            rows = sorted(((100.0 * (v - 1.0), b, cnt[b]) for b, v in g.items()), key=lambda r: (-r[0], r[1]))
            self.cache[n] = rows
        return self.cache[n]

    def switch_time(self, ver):
        """the first moment the version's condition holds (a moment just after a trade ends), else None"""
        for i, o in enumerate(self.outs):
            st = self.standings(o + 1e-6)
            if ver == "A" and len(st) >= K:
                return o + 1e-6
            if ver == "B" and sum(r[0] > 0 for r in st) >= K:
                return o + 1e-6
            if ver == "C" and st:
                return o + 1e-6
        return None

    def pool(self, now, ver):
        st = self.standings(now)
        if ver == "B":
            st = [r for r in st if r[0] > 0]
        return st[:K]


def run_day(d, TR, BD, ACCT, ver, rules):
    bd, T = BD[d], BD[d].switch_time(ver)
    taken, free_at, info = [], -1.0, {"switch": T, "pools": [], "before": 0, "after": 0}
    for t in ACCT[d]:                                # phase 1: the original conductor, untouched
        if T is not None and trig(t) >= T:
            break
        u = dict(t); u["book"] = t.get("src") or t.get("book"); u["src"] = u["book"]; u["_tr"] = trig(t); u["_out"] = float(t["t_out"]); u["_phase"] = "four"
        taken.append(u); free_at = u["_out"]; info["before"] += 1
    if T is None:
        return taken, info
    last_pool = None
    v4 = set(cond.REGIME_V4_BOOKS) | {cond.REGIME_NOISE_BOOK}
    i = 0; evs = [u for u in TR[d] if u["_tr"] >= T]
    while i < len(evs):                              # phase 2: the top five of the moment
        now = evs[i]["_tr"]; j = i
        while j < len(evs) and evs[j]["_tr"] == now:
            j += 1
        same = evs[i:j]; i = j
        if now < free_at:
            continue
        st = bd.pool(now, ver); names = [r[1] for r in st]
        if tuple(names) != last_pool:
            info["pools"].append({"t": now, "pool": [(r[1], round(r[0], 1)) for r in st]}); last_pool = tuple(names)
        for u in sorted((u for u in same if u["book"] in names), key=lambda u: names.index(u["book"])):
            if rules:
                lead = None
                if cond.REGIME_V4_LEAD not in names:
                    lead = next((n for n in names if n not in v4), None)
                extra = tuple(n for n in names if n not in v4 and n != lead)
                if cond.regime_admit(d, {"book": u["book"], "tier": 1}, u, closed=taken, now_s=now, lead=lead, extra=extra):
                    continue
            u = dict(u); u["_phase"] = "top5"; u["_rank"] = names.index(u["book"]) + 1
            taken.append(u); free_at = u["_out"]; info["after"] += 1
            break
    return taken, info


def summ(by, dl):
    s, rows = C.walk(by, dlist=dl)
    return {"end_rs": round(s["end_rs"]), "trades": s["trades"], "lost": s["lost"], "won": s["won"], "up_days": s["up_days"],
            "down_days": s["down_days"], "worst_day_pct": round(s["worst_day_pct"], 1), "max_dd_pct": round(s["max_drawdown_pct"], 1),
            "per_day_pct": {d: round(v, 2) for d, v in s["per_day_pct"].items()}}, rows


def main():
    t0 = time.time(); cond.SAME_SIDE_FROM = "2026-10-01"
    TR = {d: day_trades(d) for d in DAYS}; BD = {d: Board(TR[d]) for d in DAYS}
    ACCT = {d: sorted(C.account_trades(d, FOUR), key=trig) for d in DAYS}
    out = {"note": __doc__, "days": DAYS, "live_days": LIVE, "src": {d: C.load()[d]["src"] for d in DAYS}, "versions": {}}
    f, _ = summ(ACCT, DAYS); fl, _ = summ(ACCT, LIVE); fn, _ = summ(ACCT, NOBIG)
    out["four"] = {"all36": f, "live10": fl, "no2big": fn}
    for b in ("c20_9y",):
        by = {d: C.book_trades(d, b) for d in DAYS}
        out[b] = {"all36": summ(by, DAYS)[0], "live10": summ(by, LIVE)[0], "no2big": summ(by, NOBIG)[0]}
    print("four", f["end_rs"], f["trades"], f["lost"], "| live", fl["end_rs"], flush=True)
    for ver in ("A", "B", "C"):
        for rules in (False, True):
            name = ver + ("_rules" if rules else "")
            by, inf = {}, {}
            for d in DAYS:
                by[d], inf[d] = run_day(d, TR, BD, ACCT, ver, rules)
            a, rows = summ(by, DAYS); l, _ = summ(by, LIVE); n, _ = summ(by, NOBIG)
            phase = {"four": [0, 0, 0.0], "top5": [0, 0, 0.0]}; members = {}; ledger = []
            flat = [u for d in DAYS for u in by[d]]
            for u, r in zip(flat, rows):                          # walk rows are in the same order (no trade was unaffordable)
                p = phase[u["_phase"]]; p[0] += 1; p[1] += r["pnl_rs"] <= 0; p[2] += r["pnl_rs"]
                if u["_phase"] == "top5":
                    m = members.setdefault(u["book"], [0, 0, 0.0]); m[0] += 1; m[1] += r["pnl_rs"] <= 0; m[2] += r["pnl_rs"]
                ledger.append({"day": r["day"], "in": u.get("time_in"), "out": u.get("time_out"), "book": u["book"], "phase": u["_phase"],
                               "rank": u.get("_rank"), "side": u.get("rr"), "ret_pct": round(float(u["ret_pct"]), 2),
                               "lots": r["lots"], "pnl_rs": round(r["pnl_rs"]), "capital_after": round(r["capital_after"])})
            assert len(flat) == len(rows), (len(flat), len(rows))
            days = {d: {"switch": inf[d]["switch"], "pool_changes": len(inf[d]["pools"]), "before": inf[d]["before"], "after": inf[d]["after"],
                        "lost": sum(float(u["ret_pct"]) <= 0 for u in by[d]), "day_pct": a["per_day_pct"][d], "four_pct": f["per_day_pct"][d],
                        "first_pool": inf[d]["pools"][0]["pool"] if inf[d]["pools"] else None,
                        "last_pool": inf[d]["pools"][-1]["pool"] if inf[d]["pools"] else None} for d in DAYS}
            out["versions"][name] = {"all36": a, "live10": l, "no2big": n, "phase": phase, "days": days,
                                     "members": dict(sorted(members.items(), key=lambda kv: -kv[1][0])[:25]), "n_members": len(members),
                                     "ledger": ledger, "pools_hand_day": inf["2026-12-08"]["pools"]}
            print(f"{name:8s} {a['end_rs']:>14,d} {a['trades']:5d} L{a['lost']:4d} dd {a['max_dd_pct']:6.1f} | live {l['end_rs']:>10,d} {l['trades']:4d} L{l['lost']:3d} "
                  f"| no2big {n['end_rs']:>12,d} | four-phase {phase['four'][0]} trades Rs {phase['four'][2]:,.0f}, top5-phase {phase['top5'][0]} trades Rs {phase['top5'][2]:,.0f}", flush=True)
    out["run_seconds"] = round(time.time() - t0)
    json.dump(out, open(os.path.join(HERE, "result.json"), "w"), indent=1, default=str)
    print("done", out["run_seconds"], "s")


if __name__ == "__main__":
    main()
