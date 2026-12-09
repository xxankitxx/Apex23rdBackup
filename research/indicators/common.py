"""6 Dec: fill apex.engine.indicators.Book from a recorded session, exactly as the engine fills it live."""
import os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from apex import fastlab as FL                      # noqa: E402
from apex.engine import avwap, indicators as IND   # noqa: E402

OPT = os.path.join(ROOT, "research", "itm5dec", "out")
OUT = os.path.join(ROOT, "research", "indicators", "out")
os.makedirs(OUT, exist_ok=True)


def load(day):
    """(D, L, book) for one recorded day: L = the council LiveDay with open interest, traded and resting quantities
    put in from the tick extract; book = the finished minute table."""
    D = FL.load_day(day)
    L = FL.live_day(D)
    p = os.path.join(OPT, f"opt_{day}.npz")
    if os.path.exists(p):
        z = np.load(p)
        if list(z["K"]) == [int(k) for k in D["K"]]:
            for j, k in enumerate(D["K"]):
                for c, rr in ((0, "CE"), (1, "PE")):
                    q = L.col[(int(k), rr)]
                    for f in ("oi", "ttq", "tbq", "tsq"):
                        getattr(L, f)[:, q] = FL._ffill0(z[f][:, j, c])
    bars = avwap.load_bars()
    prior = [bars[d] for d in sorted(bars) if d < day][-avwap.LOOK:]
    B = IND.Book(day, prior)
    n = IND.NB * 60
    B.sec["px"][:n + 1] = FL._ffill0(D["fmid"])[:n + 1]
    B.sec["cv"][:n + 1] = FL._ffill0(D["fvol"])[:n + 1]
    B.sec["bq"][:n + 1] = D["fbq"][:n + 1]
    B.sec["aq"][:n + 1] = D["faq"][:n + 1]
    for b in range(IND.NB):
        B.close(b, L)
    return D, L, B
