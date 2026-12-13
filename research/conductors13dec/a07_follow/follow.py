"""a07: conductors that follow whichever books are leading, using only what was known at the time.

Own walker: one position at a time, first trigger wins (trigger_t, else t_in), hold to the book's own exit (t_out),
next trade only once flat (trigger_t >= the held trade's t_out). Money by C.walk (whole lots, all-in, carried).
"Profit so far today" of a book = compounded ret_pct of its trades that ENDED (t_out < now) earlier that day.
Day-to-day ranking = compounded ret_pct of all the book's trades over the previous N days (days before today only).
"""
import json
import os
import sys
import time
from bisect import bisect_left

sys.path.insert(0, r"D:\ApexOptions\research\conductors13dec")
import common as C  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
FOUR = ["ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk"]
DAYS = C.days()
LIVE = C.live_days()
BOOKS = C.books()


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
    """profit so far today per book, from trades that ended strictly before the query time"""

    def __init__(self, trades):
        self.closed = sorted(trades, key=lambda u: u["_out"])
        self.outs = [u["_out"] for u in self.closed]
        self.cache = {}
        self.open_by_book = {}
        for u in trades:
            self.open_by_book.setdefault(u["book"], []).append(u)

    def standings(self, now, need_pos=False):
        n = bisect_left(self.outs, now)          # t_out < now
        key = (n, need_pos)
        if key not in self.cache:
            self.cache[key] = self._st(n, need_pos)
        return self.cache[key]

    def _st(self, n, need_pos):
        g, cnt = {}, {}
        for u in self.closed[:n]:
            g[u["book"]] = g.get(u["book"], 1.0) * (1.0 + float(u["ret_pct"]) / 100.0)
            cnt[u["book"]] = cnt.get(u["book"], 0) + 1
        rows = [(100.0 * (v - 1.0), b, cnt[b]) for b, v in g.items()]
        if need_pos:
            rows = [r for r in rows if r[0] > 0]
        rows.sort(key=lambda r: (-r[0], r[1]))
        return rows

    def holding(self, book, now):
        """side held by book at `now` (entered at or before now, not yet out), else None"""
        for u in self.open_by_book.get(book, []):
            if float(u["t_in"]) <= now < u["_out"]:
                return u["rr"]
        return None


def walk_day(trades, admit, prio=None, log=None):
    """admit(u, now) -> (ok, note). prio(u) -> sort key among same-instant triggers."""
    if prio:
        trades = sorted(trades, key=lambda u: (u["_tr"], prio(u)))
    taken, free_at = [], -1.0
    for u in trades:
        if u["_tr"] < free_at:
            continue
        ok, note = admit(u, u["_tr"])
        if ok:
            taken.append(u); free_at = u["_out"]
            if log is not None:
                log.append({"book": u["book"], "time_in": u.get("time_in"), "time_out": u.get("time_out"), "side": u["rr"],
                            "ret_pct": u["ret_pct"], "why": note})
    return taken


def summ(by_day, dlist):
    s, rows = C.walk(by_day, dlist=dlist)
    return {"end_rs": round(s["end_rs"]), "end": C.inr(s["end_rs"]), "trades": s["trades"], "lost": s["lost"], "won": s["won"],
            "unaffordable": s["unaffordable"], "up_days": s["up_days"], "down_days": s["down_days"],
            "worst_day_pct": round(s["worst_day_pct"], 1), "max_dd_pct": round(s["max_drawdown_pct"], 1)}


def report(name, by_day, out):
    out[name] = {"all36": summ(by_day, DAYS), "live10": summ(by_day, LIVE)}
    a, l = out[name]["all36"], out[name]["live10"]
    print(f"{name:42s} {a['end']:>20s} {a['trades']:4d} L{a['lost']:4d} W{a['won']:4d} worst {a['worst_day_pct']:7.1f} | live {l['end']:>16s} {l['trades']:3d} L{l['lost']:3d}", flush=True)


def main():
    t0 = time.time()
    TR = {d: day_trades(d) for d in DAYS}
    BD = {d: Board(TR[d]) for d in DAYS}
    print(f"loaded {sum(len(v) for v in TR.values())} trades in {time.time() - t0:.0f}s", flush=True)
    out, hand = {}, {}
    HAND_DAY = "2026-12-03"

    # baselines
    base = {}
    for b in BOOKS:
        s, _ = C.walk_book(b)
        base[b] = s["end_rs"]
    best = max(base, key=base.get)
    report(f"best single book ({best})", {d: C.book_trades(d, best) for d in DAYS}, out)
    acct = {d: C.account_trades(d, FOUR) for d in DAYS}
    report("today's four, live rules", acct, out)
    four_mine = {d: walk_day([u for u in TR[d] if u["book"] in FOUR], lambda u, n: (True, ""), prio=lambda u: FOUR.index(u["book"])) for d in DAYS}
    report("today's four, this walker (no live rules)", four_mine, out)
    every = {d: walk_day(TR[d], lambda u, n: (True, "")) for d in DAYS}
    report("all 120 books, first trigger wins", every, out)

    # 1. intraday leaders
    for need_pos in (False, True):
        for k in (1, 3, 5, 10):
            name = f"1. top-{k} so far today" + (" (and in profit)" if need_pos else "")
            by = {}
            for d in DAYS:
                bd = BD[d]
                def admit(u, now, bd=bd, k=k):
                    st = bd.standings(now, need_pos)[:k]
                    names = [r[1] for r in st]
                    if u["book"] in names:
                        return True, f"{u['book']} is #{names.index(u['book']) + 1} so far: " + ", ".join(f"{r[1]} {r[0]:+.1f}% ({r[2]} closed)" for r in st)
                    return False, ""
                lg = [] if d == HAND_DAY else None
                by[d] = walk_day(TR[d], admit, log=lg)
                if lg is not None:
                    hand[name] = lg
            report(name, by, out)
    # 1b. two of the current top-3 already holding the same side
    for scope in ("any", "top10"):
        name = f"1b. 2 of top-3 holding same side, {'any book' if scope == 'any' else 'book in top-10'}"
        by = {}
        for d in DAYS:
            bd = BD[d]
            def admit(u, now, bd=bd, scope=scope):
                st = bd.standings(now)
                top3 = [r[1] for r in st[:3]]
                if scope == "top10" and u["book"] not in [r[1] for r in st[:10]]:
                    return False, ""
                same = [b for b in top3 if b != u["book"] and bd.holding(b, now) == u["rr"]]
                if len(same) >= 2:
                    return True, f"{u['book']} {u['rr']}; top-3 now {top3}; holding {u['rr']}: {same}"
                return False, ""
            lg = [] if d == HAND_DAY else None
            by[d] = walk_day(TR[d], admit, log=lg)
            if lg is not None:
                hand[name] = lg
        report(name, by, out)

    # 2. day-to-day leaders
    G = {d: {} for d in DAYS}
    for d in DAYS:
        for u in TR[d]:
            G[d][u["book"]] = G[d].get(u["book"], 1.0) * (1.0 + float(u["ret_pct"]) / 100.0)
    picks = {}
    for N in (1, 3, 5, 10):
        for k in (1, 3, 5):
            name = f"2. top-{k} over previous {N} days"
            by_mine, by_live, pk = {}, {}, {}
            for i, d in enumerate(DAYS):
                prev = DAYS[max(0, i - N):i]
                if not prev:
                    by_mine[d] = []; by_live[d] = []; pk[d] = []
                    continue
                sc = {}
                for b in BOOKS:
                    v = 1.0
                    for p in prev:
                        v *= G[p].get(b, 1.0)
                    sc[b] = v
                top = sorted(BOOKS, key=lambda b: (-sc[b], b))[:k]
                pk[d] = [(b, round(100 * (sc[b] - 1), 1)) for b in top]
                by_mine[d] = walk_day([u for u in TR[d] if u["book"] in top], lambda u, n: (True, ""), prio=lambda u, top=top: top.index(u["book"]))
                by_live[d] = C.account_trades(d, top)
            picks[name] = {d: pk[d] for d in LIVE}
            report(name + " [this walker]", by_mine, out)
            report(name + " [live rules]", by_live, out)

    # 3. the four plus top-3 so far today as extra members after them
    for need_pos in (False, True):
        name = "3. four + top-3 so far today" + (" (in profit)" if need_pos else "")
        by, by_h = {}, {}
        for d in DAYS:
            bd = BD[d]
            def admit(u, now, bd=bd):
                if u["book"] in FOUR:
                    return True, f"{u['book']} is one of the four"
                st = bd.standings(now, need_pos)[:3]
                names = [r[1] for r in st]
                if u["book"] in names:
                    return True, f"{u['book']} in top-3 so far: " + ", ".join(f"{r[1]} {r[0]:+.1f}%" for r in st)
                return False, ""
            def pr(u):
                return FOUR.index(u["book"]) if u["book"] in FOUR else 9
            lg = [] if d == HAND_DAY else None
            by[d] = walk_day(TR[d], admit, prio=pr, log=lg)
            if lg is not None:
                hand[name] = lg
            # hybrid: the four's live-rules trades kept as they are, top-3 trades fill in; first trigger wins
            ac = []
            for t in acct[d]:
                u = dict(t); u["book"] = t.get("src") or t.get("book"); u["_tr"] = trig(t); u["_out"] = float(t["t_out"]); ac.append(u)
            extra = [u for u in TR[d] if u["book"] not in FOUR]
            def admit_h(u, now, bd=bd):
                if u.get("_acct"):
                    return True, ""
                return (u["book"] in [r[1] for r in bd.standings(now, need_pos)[:3]]), ""
            for u in ac:
                u["_acct"] = True
            by_h[d] = walk_day(ac + extra, admit_h, prio=lambda u: 0 if u.get("_acct") else 1)
        report(name + " [this walker]", by, out)
        report(name + " [four's live-rules trades + top-3]", by_h, out)

    json.dump({"results": out, "hand_check_day": HAND_DAY, "hand_check": hand, "day_to_day_picks_live_days": picks,
               "best_single_book": best, "run_seconds": round(time.time() - t0)},
              open(os.path.join(HERE, "result.json"), "w"), indent=1, default=str)
    print(f"done {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
