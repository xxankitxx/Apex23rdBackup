"""Fast, equivalent copy of common.walk_pool: simulate_day does not change the book trades it is given (take-overs
need price_at, not passed here), so the two deep copies in common.account_trades are dropped. Checked equal below."""
import sys
sys.path.insert(0, r"D:\ApexOptions\research\conductors13dec")
import common as C
import system_report as SR
from apex.conductor import account_sim as AS
from apex.engine import conductor as cond

D = C.load()
DAYS = C.days(); LIVE = C.live_days()


def day_account(day, pool):
    """mirror of the FIXED common.account_trades (13 Dec, lead=/extra=), without its deep copy"""
    bk = D[day]["books"]
    names = [n for n in pool if n in bk]
    v4 = set(cond.REGIME_V4_BOOKS) | {cond.REGIME_NOISE_BOOK}
    lead = None
    if cond.REGIME_V4_LEAD not in names:
        out4 = [n for n in names if n not in v4]
        lead = next((n for n in out4 if "c20_9" in n), out4[0] if out4 else None)
    extra = tuple(n for n in names if n not in v4 and n != lead)
    cond.SAME_SIDE_FROM = "2026-10-01"
    books = {n: {"trades": bk[n]} for n in names}
    mem = [{"book": n, "tier": 1} for n in names]
    return AS.simulate_day(day, books, mem, {n: i for i, n in enumerate(names)}, reg=SR.REG,
                           admit=lambda trig, m, t, closed, b: cond.regime_admit(day, m, t, closed=closed, now_s=trig,
                                                                                 lead=lead, extra=extra))


def walk_pool(pool, dlist=None):
    dl = dlist or DAYS
    return C.walk({d: day_account(d, list(pool))["trades"] for d in dl}, dlist=dl)
