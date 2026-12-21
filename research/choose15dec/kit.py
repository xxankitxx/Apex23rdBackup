"""15 Dec 2026: shared kit for the ten-agent study "the best way of choosing the live conductor at any moment".
Read-only on research/conductors13dec (trades_full.pkl). No replay, no engine, nothing written outside the caller's folder.

    import sys; sys.path.insert(0, r"D:\\ApexOptions\\research\\choose15dec"); import kit as K

MONEY (owner's rule, never change it): Rs 1,00,000 at the start, ALL the money in every trade in whole lots of 65,
profit or loss carried to the next trade and the next day. No position sizing of any kind.

What you get
  K.DAYS (36), K.LIVE (10 live days), K.H1 / K.H2 (first / last 18 days), K.BIG (the two days that carry most totals)
  K.FOUR                      today's live conductor, in priority order
  K.BOOKS                     all 120 books
  K.trades(day)               every book's trades that day, each a dict with book, _tr (trigger second), _out (exit second),
                              rr (side), entry, exit, ret_pct, time_in, time_out, strike, spot_in, weather_trig ... sorted by _tr
  K.board(day)                K.board(day).standings(now) -> [(profit_pct_so_far, book, finished_trades)], best first, from the
                              trades each book had FINISHED strictly before `now` (each book alone on paper). The only
                              intraday ranking that is honest: nothing after `now` is used.
  K.book_day(day, book)       that book's own trades
  K.account(day, names, admit=None)
                              the ENGINE'S OWN account simulator for one day: one trade at a time, the first signal among
                              `names` (priority = position in the list) takes the money, held to the book's own exit.
                              admit(trig, member, trade, closed, books) -> None to take the trade, or a text to refuse;
                              it is called only while the account holds no trade (closed = the account's finished trades
                              that day). Default admit = the live rules for today's four (K.live_rule).
  K.live_rule(day, member, trade, closed, trig, lead=None, extra=())
                              conductor.regime_admit: the live account's own yes/no. lead = a book put in the Leader's place,
                              extra = books added the way the engine adds an extra book to a shadow account.
  K.four_days()               {day: trades} of today's four under the live rules (the baseline, cached in memory)
  K.evaluate(by_day)          the standard scorecard: all 36 days, 10 live days, first 18 / last 18, without the two big
                              days, with real costs (0.5 % a side, at most Rs 25 lakh in one trade), and a DAY-BY-DAY table
                              (day, kind, trades, lost, books used, day %, money at the end of the day, the four's day % and
                              money) plus the full ledger (every trade with lots, rupees and money after).
  K.save(folder, name, by_day, how, extra=None)
                              writes <folder>/<name>.json with K.evaluate(by_day) and your text `how`; returns the scorecard
  K.line(name, sc)            one printed line of a scorecard
Check figures: K.evaluate(K.four_days()) -> all36 Rs 33,91,32,844 (257 trades, 115 lost), live10 Rs 2,83,326 (65, 31 lost)."""
import copy, json, os, sys
from functools import lru_cache
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path[:0] = [os.path.join(ROOT, "conductors13dec"), os.path.join(ROOT, "dynpool15dec"), os.path.join(ROOT, "winners"), os.path.dirname(ROOT)]
import common as C                          # noqa: E402
import system_report as SR                  # noqa: E402
from apex.engine import conductor as cond   # noqa: E402
from run import Board, day_trades           # noqa: E402

cond.SAME_SIDE_FROM = "2026-10-01"          # today's rules on every taped day, as research/conductors13dec does
FOUR = ["ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk"]
DAYS, LIVE, BOOKS = C.days(), C.live_days(), C.books()
H1, H2 = DAYS[:18], DAYS[18:]
BIG = ("2026-10-27", "2026-11-17"); NOBIG = [d for d in DAYS if d not in BIG]
LOT, START = C.LOT, C.START
KIND = {d: C.load()[d]["src"] for d in DAYS}


@lru_cache(maxsize=None)
def trades(day):
    return day_trades(day)


@lru_cache(maxsize=None)
def board(day):
    return Board(trades(day))


def book_day(day, book):
    return C.book_trades(day, book)


def live_rule(day, member, trade, closed, trig, lead=None, extra=()):
    return cond.regime_admit(day, member, trade, closed=closed, now_s=trig, lead=lead, extra=tuple(extra))


def account(day, names, admit=None):
    D = C.load()[day]["books"]; names = [n for n in names if n in D]
    bk = {n: {"trades": copy.deepcopy(D[n])} for n in names}
    if admit is None:
        admit = lambda trig, m, t, closed, books: live_rule(day, m, t, closed, trig)
    mem = [{"book": n, "tier": 1} for n in names]
    return SR.AS.simulate_day(day, bk, mem, {n: i for i, n in enumerate(names)}, reg=SR.REG, admit=admit)["trades"]


_FOUR = {}


def four_days():
    if not _FOUR:
        _FOUR.update({d: account(d, FOUR) for d in DAYS})
    return _FOUR


def _src(t):
    return t.get("src") or t.get("book")


def _walk(by, dl, rate=0.0, cap_limit=None):
    cap, peak, dd, rows, per = float(START), float(START), 0.0, [], {}
    for d in dl:
        c0 = cap
        for t in by.get(d) or []:
            e, x = float(t["entry"]), float(t["exit"])
            if e <= 0:
                continue
            lots = int(cap // (e * LOT * (1 + rate)))
            if cap_limit is not None:
                lots = min(lots, int(cap_limit // (e * LOT)))
            if lots < 1:
                continue
            q = lots * LOT; pnl = q * (x - e) - rate * q * (e + x); cap += pnl
            peak = max(peak, cap); dd = min(dd, cap / peak - 1.0)
            rows.append({"day": d, "t_in": t.get("t_in"), "t_out": t.get("t_out"), "in": t.get("time_in"), "out": t.get("time_out"), "book": _src(t), "side": t.get("rr"), "strike": t.get("strike"),
                         "entry": e, "exit": x, "ret_pct": round(100.0 * (x / e - 1.0), 2), "lots": lots, "pnl_rs": round(pnl), "money_after": round(cap)})
        per[d] = (100.0 * (cap / c0 - 1.0) if c0 > 0 else 0.0, cap)
    lost = sum(r["pnl_rs"] <= 0 for r in rows); dv = [v[0] for v in per.values()]
    return {"end_rs": round(cap), "trades": len(rows), "lost": lost, "won": len(rows) - lost, "up_days": sum(v > 0 for v in dv),
            "down_days": sum(v < 0 for v in dv), "worst_day_pct": round(min(dv), 1) if dv else 0.0, "deepest_fall_pct": round(100.0 * dd, 1)}, rows, per


def evaluate(by_day):
    """by_day: {day: [trades in time order]} for all of K.DAYS (a missing day = no trade)."""
    f = four_days()
    a, rows, per = _walk(by_day, DAYS); fa, _, fper = _walk(f, DAYS)
    sc = {"all36": a, "live10": _walk(by_day, LIVE)[0], "first18": _walk(by_day, H1)[0], "last18": _walk(by_day, H2)[0],
          "no_big_days": _walk(by_day, NOBIG)[0], "real_costs": _walk(by_day, DAYS, 0.005, 25e5)[0],
          "real_costs_live10": _walk(by_day, LIVE, 0.005, 25e5)[0],
          "four_all36": fa, "four_live10": _walk(f, LIVE)[0], "four_last18": _walk(f, H2)[0], "four_real_costs": _walk(f, DAYS, 0.005, 25e5)[0]}
    days = []
    for d in DAYS:
        ts = by_day.get(d) or []; books = {}
        for t in ts:
            books[_src(t)] = books.get(_src(t), 0) + 1
        days.append({"day": d, "kind": KIND[d], "trades": len(ts), "lost": sum(float(t["exit"]) <= float(t["entry"]) for t in ts),
                     "books": books, "day_pct": round(per[d][0], 2), "money_end": round(per[d][1]),
                     "four_trades": len(f[d]), "four_day_pct": round(fper[d][0], 2), "four_money_end": round(fper[d][1])})
    sc["days_better_than_four"] = sum(x["day_pct"] > x["four_day_pct"] + 1e-9 for x in days)
    sc["days_worse_than_four"] = sum(x["day_pct"] < x["four_day_pct"] - 1e-9 for x in days)
    sc["day_by_day"] = days; sc["ledger"] = rows
    return sc


def save(folder, name, by_day, how, extra=None):
    sc = evaluate(by_day); sc["name"] = name; sc["how"] = how
    if extra is not None:
        sc["extra"] = extra
    os.makedirs(folder, exist_ok=True)
    json.dump(sc, open(os.path.join(folder, name + ".json"), "w", encoding="utf-8"), indent=1, default=str)
    return sc


def line(name, sc):
    a, l, h, r = sc["all36"], sc["live10"], sc["last18"], sc["real_costs"]
    return (f"{name[:44]:44s} all36 {C.inr(a['end_rs']):>20s} {a['trades']:5d} L{a['lost']:4d} fall {a['deepest_fall_pct']:6.1f} | live {C.inr(l['end_rs']):>13s} "
            f"{l['trades']:4d} L{l['lost']:3d} | last18 {C.inr(h['end_rs']):>16s} | costs {C.inr(r['end_rs']):>15s} | days +{sc['days_better_than_four']} -{sc['days_worse_than_four']}")
