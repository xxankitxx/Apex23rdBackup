"""Display-only estimates for the live Summit book. Never consumed by an order rule."""
from functools import lru_cache
from pathlib import Path
import json
import math

SOURCES = ("ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk", "spot_pb45")
TABLE = Path(__file__).with_name("summit_odds.json")
MIN_SECONDS = 60
PAIR_MIN_SECONDS = 30   # 25 Dec: the pair's own count starts half a minute after the purchase (research/ui30/doc195/03.md)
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


PAIR_MIN_TRADES, PAIR_MIN_DAYS = 25, 15   # 25 Dec: a count under this says nothing (research/ui30/doc195/03.md)


@lru_cache(maxsize=1)
def load_pair():
    """The pair's own counted outcomes (research/live23dec/odds/build.py), or None when the file cannot be used."""
    try:
        with TABLE.with_name("summit_odds_pair.json").open(encoding="utf8") as f:
            own = json.load(f)
        bands, books = own["bands"], own["books"]
        if (own["version"] != 1 or [b["lo"] for b in bands] != [0, 20, 40, 60, 80]
                or not all(0 <= b["happened"] <= 100 and b["n"] > 0 for b in bands)
                or not all(0 <= b["won"] <= b["n"] and b["n"] > 0 for b in books.values())):
            return None
        return own
    except (OSError, ValueError, KeyError, TypeError):
        return None


def chance(day, position, quote, now, *, blackout=False, table=None, pair=None):
    """One price basis and one estimate for the position panel and trade card.

    23 Dec: the model comes from the OLD account's paper replay. On the pair's own 98 trades it said 95 % where 75 %
    ended in profit. While the pair is the live account the number shown is therefore the counted share of the pair's
    own trades that stood in the same band; the model only picks the band (model_p)."""
    try:
        if pair is None:
            from .. import config
            pair = table is None and config.pair_on(str(day))
        out = _chance(day, position, quote, now, blackout=blackout, table=table,
                      start=PAIR_MIN_SECONDS if pair else MIN_SECONDS)
        if not pair:
            return out
        own = load_pair()
        book = own and own["books"].get(position.get("src"))
        if not book:
            return dict(method=out["method"], p=None, p_show=None, source="unavailable", basis="pair",
                        reason="The pair's own record is not available")
        rate = round(100 * book["won"] / book["n"], 1)
        out.update(basis="pair", earlier=book.get("earlier"), book_n=book["n"], book_won=book["won"], book_p=rate, trades=own["trades"],
                   days=own["days"], first=own["first"], last=own["last"])
        for k in ("brier", "brier_flat", "validated", "tested_days"):       # the old account's proof, not this one's
            out.pop(k, None)
        if out.get("p") is None:
            return out
        if out["source"] == "held estimate":
            band = own["bands"][min(4, int(out["p"] / 20))]
            if band["n"] < PAIR_MIN_TRADES or band["days"] < PAIR_MIN_DAYS:
                out.update(model_p=out["p"], p=None, p_show=None, source="unavailable", band=None,
                           reason=f"Only {band['n']} past trades like this, too few to count")
                return out
            out.update(model_p=out["p"], p=band["happened"], p_show=band["happened"], band=band)
        else:
            out.update(p=rate, p_show=rate)
        return out
    except Exception:                                   # display only: never the old account's number in its place
        return dict(method="summit_net_v1", p=None, p_show=None, source="unavailable", basis="pair",
                    reason="Reference model unavailable")


def _chance(day, position, quote, now, *, blackout=False, table=None, start=MIN_SECONDS):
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
        if any(type(x) is not int for x in (stats["won"], stats["n"], tbl["won"], tbl["n"])) or not (
                0 <= stats["won"] <= stats["n"] <= tbl["n"] and
                0 <= stats["won"] <= tbl["won"] <= tbl["n"] and stats["n"] > 0):
            return missing("Invalid source history counts")
        rate = prior(stats["won"], stats["n"], tbl["won"]/tbl["n"])
        out.update(book_n=stats["n"], book_won=stats["won"], book_p=round(rate*100,1),
                   trades=tbl["n"], days=tbl["days"], last=tbl["last"], held_s=int(held),
                   brier=tbl["proof"]["brier"], brier_flat=tbl["proof"]["flat"],
                   validated=tbl["proof"]["trades"], tested_days=tbl["proof"]["days"])
        if blackout:
            return missing("Feed paused during a data gap")
        if held < start:
            return dict(out, source="entry reference", p=out["book_p"], p_show=out["book_p"],
                        price_basis="historical source rate", full_quantity=False)
        if held > MAX_SECONDS:
            return missing("Beyond the 30-minute validation window")
        if not quote or quote.get("key") != position["key"]:
            return missing("Waiting for a fresh two-sided quote")
        bid, ask, age, paid = quote.get("bid"), quote.get("ask"), quote.get("age"), position.get("entry_ask")
        if not all(isinstance(x, (float, int)) and not isinstance(x, bool) and math.isfinite(x)
                   for x in (bid, ask, age, paid)):
            return missing("Missing entry ask or current quote")
        if not (0 < bid <= ask and 0 <= age <= 5 and paid > 0):
            return missing("Stale or crossed quote")
        g = 100*(bid/paid-1)
        if not math.isfinite(g):
            return missing("Invalid quoted return")
        p = 100*predict(tbl["weights"], src, held, g, position.get("expiry")==str(day))
        shown = round(p,1)
        band = tbl["bands"][min(4, int(shown/20))]
        return dict(out, p=shown, p_show=shown, source="held estimate", gain_pct=round(g,2),
                    price_basis="top bid versus entry ask", full_quantity=False,
                    bid=bid, age=round(age,2), paid=paid, band=band,
                    clipped=not -12 <= g <= 20)
    except (KeyError, IndexError, TypeError, ValueError, ArithmeticError, OSError):
        return missing("Reference model unavailable")
