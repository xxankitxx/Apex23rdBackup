"""Display-only estimates for the live Summit book. Never consumed by an order rule."""
from functools import lru_cache
from pathlib import Path
import json
import math

SOURCES = ("ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk", "spot_pb45")
TABLE = Path(__file__).with_name("summit_odds.json")
MIN_SECONDS = 60
MAX_SECONDS = 1800
STRENGTH = 20


def features(source, seconds, gain, expiry):
    m = math.log(max(1, min(seconds / 60, 30)))
    g = min(20., max(-12., gain)) / 5.
    return [1., *(float(source == b) for b in SOURCES), float(expiry), m, g, g*m]


def predict(weights, source, seconds, gain, expiry):
    x = features(source, seconds, gain, expiry)
    if len(x) != len(weights):
        raise ValueError("incorrect model dimension")
    score = sum(a*b for a,b in zip(x,weights))
    if not math.isfinite(score):
        raise ValueError("invalid model score")
    return 1 / (1 + math.exp(-min(30, max(-30, score))))


def prior(won, n, base):
    return (won + STRENGTH * base)/(n + STRENGTH)


@lru_cache(maxsize=1)
def load():
    with TABLE.open(encoding="utf8") as f:
        model = json.load(f)
    if model["version"] != 1 or model["sources"] != list(SOURCES):
        raise ValueError("incompatible probability file")
    return model


def chance(day, position, quote, now, *, blackout=False, table=None):
    """One price basis and one estimate for the position panel and trade card."""
    out = dict(method="summit_net_v1", p=None, p_show=None, source="unavailable")
    def missing(reason):
        return dict(out, reason=reason)
    try:
        tbl = load() if table is None else table
        if str(day) <= tbl["last"]:
            return missing("Reference dates must precede this session")
        src = position.get("src")
        if src not in SOURCES or src not in tbl["books"]:
            return missing("No matching source history")
        held = float(now) - float(position["t_in"])
        if not math.isfinite(held) or held < 0:
            return missing("Invalid holding time")
        stats = tbl["books"][src]
        rate = prior(stats["won"], stats["n"], tbl["won"]/tbl["n"])
        out.update(book_n=stats["n"], book_won=stats["won"], book_p=round(rate*100,1),
                   trades=tbl["n"], days=tbl["days"], last=tbl["last"], held_s=int(held),
                   brier=tbl["proof"]["brier"], brier_flat=tbl["proof"]["flat"],
                   validated=tbl["proof"]["trades"], tested_days=tbl["proof"]["days"])
        if blackout:
            return missing("Feed paused during a data gap")
        if held < MIN_SECONDS:
            return dict(out, source="entry reference", p=out["book_p"], p_show=out["book_p"])
        if held > MAX_SECONDS:
            return missing("Beyond the 30-minute validation window")
        if not quote or quote.get("key") != position["key"]:
            return missing("Waiting for a fresh two-sided quote")
        bid, ask, age, paid = quote.get("bid"), quote.get("ask"), quote.get("age"), position.get("entry_ask")
        if not all(isinstance(x, (float,int)) and math.isfinite(x) for x in (bid, ask, age, paid)):
            return missing("Missing entry ask or current quote")
        if not (0 < bid <= ask and 0 <= age <= 5 and paid > 0):
            return missing("Stale or crossed quote")
        g = 100*(bid/paid-1)
        p = 100*predict(tbl["weights"], src, held, g, position.get("expiry")==str(day))
        shown = round(p,1)
        band = tbl["bands"][min(4, int(shown/20))]
        return dict(out, p=shown, p_show=shown, source="held estimate", gain_pct=round(g,2),
                    bid=bid, age=round(age,2), paid=paid, band=band,
                    clipped=not -12 <= g <= 20)
    except (KeyError, IndexError, TypeError, ValueError, ArithmeticError, OSError):
        return missing("Reference model unavailable")
