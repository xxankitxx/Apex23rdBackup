"""a light copy of apex/conductor/account_sim.simulate_day for the five pool books, for permutation work
(lab.account re-reads the rule register and rebuilds 124 books a day on every call). The logic is the engine's:
walk the pool trades by trigger time (same time: pool order), take the first that is not refused while flat, whole
lots on the account's own capital, hold to the trade's own exit. Verified against lab.account in s13."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a05_breadth")
from common import lab  # noqa: E402
import numpy as np  # noqa: E402

from apex import config  # noqa: E402

LOT = config.LOT_SIZE
START = float(config.START_CAPITAL)


def build():
    """{day: list of rows (trig, prio, book, t_out, entry, exit)} sorted as the simulator sorts, and for each day the
    row -> key (book, trig*100) so that masks made on conds.pool_trades() can be mapped onto the rows."""
    B = lab.books_by_day()
    out = {}
    for day in lab.DISCOVERY:
        rows = []
        for prio, b in enumerate(lab.LIVE_POOL):
            for t in (B[day].get(b) or {}).get("trades") or []:
                if t.get("entry") is None or t.get("exit") is None or t.get("t_in") is None:
                    continue
                trig = float(t["trigger_t"]) if t.get("trigger_t") is not None else float(t["t_in"])
                rows.append((trig, prio, b, float(t["t_out"]), float(t["entry"]), float(t["exit"])))
        rows.sort(key=lambda x: (x[0], x[1]))
        out[day] = rows
    return out


def keys(rows):
    return [(r[2], int(round(r[0] * 100))) for r in rows]


def day_pct(rows, blocked):
    """the day's result in % with rows[i] refused where blocked[i] is True; also (trades, losers)."""
    cap = START
    h_trig = h_out = None
    h_book = None
    n = los = 0
    for i, (trig, _prio, b, t_out, px, ex) in enumerate(rows):
        if h_trig is not None:
            if trig <= h_trig:
                continue
            if trig < h_out or (trig == h_out and b == h_book):
                continue
            h_trig = None
        if blocked[i]:
            continue
        lots = int(cap // (px * LOT))
        if lots < 1:
            continue
        pnl = round((ex - px) * lots * LOT, 2)
        cap = round(cap + pnl, 2)
        h_trig, h_out, h_book = trig, t_out, b
        n += 1
        los += pnl < 0
    return round(100.0 * (cap / START - 1.0), 3), n, los
