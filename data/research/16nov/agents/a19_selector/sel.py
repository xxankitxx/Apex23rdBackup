"""sel.py: the scenario selector, as a causal walk-forward rule (agent a19_selector).

A book (or its signal group) may trade in a scenario cell on day d only if its OWN paper record in that cell over the
EARLIER discovery days passes a fixed test. Nothing from day d or later is used. The record is every trade the book
made on paper (whether or not any account copied it) that the live account could have copied (|delta| >= 0.52).

    import sel
    res = sel.run(members, cells=("exp", "tod"), test=sel.T1, mode="add", evidence="book")
"""
import os
import sys
from datetime import datetime

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab  # noqa: E402
from apex import config  # noqa: E402

DAYS = list(lab.DISCOVERY)
EXPIRY = set(lab.EXPIRY)
C20 = list(lab.LIVE_POOL)
MIN_DELTA = float(getattr(config, "CONDUCTOR_MIN_DELTA", 0.52) or 0.52)

# one representative per signal, chosen BEFORE any result was seen: the base book the others are derived from in
# apex/config.py (or the only book of the signal). Order = config order of the families, after the five c20 books.
REPS = ["lvl_trail_re", "t28_fill", "spot_dc12_t12", "spot_ft_prem10", "spot_dual", "spot_pb45", "spot_orb45", "apex_edge",
        "m2.0_s0.5", "fade_switch", "straddle_spike", "n01_absorb", "n01_release", "n02_relax", "n06_lead", "p02_clock", "p02_top1",
        "p05_adaptive", "s01_transmit", "s03_recruit", "thr_sis", "thr_hw", "fade20", "orbfade", "fade3x"]
CONTROLS = ["random_entry", "futures_only", "premium_momentum", "n01_ctl_flow", "n01_ctl_price", "n02_ctl_mr", "n06_ctl_breadth",
            "p02_ctl_mom", "s01_ctl_cash", "s01_ctl_sfut"]

_BT = None


def _bt():
    global _BT
    if _BT is None:
        _BT = {r["book"]: r for r in lab.books_table().to_dict("records")}
    return _BT


def group(book):
    """signal group of a book: near-identical books that share one entry signal (to pool the evidence)."""
    fam = (_bt().get(book) or {}).get("family", "?")
    base = book
    for suf in ("_r002", "_r003", "_r004", "_r005"):
        if base.endswith(suf):
            base = base[: -len(suf)]
    if fam in ("c20", "c20_twin", "raw"):
        return "c20"
    if fam in ("t28", "lvl"):
        return "pb45"                      # t28 books are lvl_trail_re plus one veto or exit each
    if fam in ("edge", "apex"):
        return "edge"
    if fam == "v1_grid":
        return "grid"
    if fam == "spot":
        if "first" in base or "ft_prem" in base:
            return "spot_first"
        if base.startswith("spot_dc12"):
            return "spot_dc"
        if base.startswith("spot_dual"):
            return "spot_dual"
        if base.startswith("spot_orb"):
            return "spot_orb"
        if base.startswith("spot_pb"):
            return "spot_pb"
    if fam == "fade":
        return "orbfade" if base == "orbfade" else "fade"
    if fam in ("fade_old", "thrust"):
        return fam if fam == "fade_old" else base
    return base                            # gen2, straddle, controls: each book is its own signal


def sod(trig):
    d = datetime.fromtimestamp(float(trig), config.IST)
    return d.hour * 3600 + d.minute * 60 + d.second


def trig_of(t):
    return float(t["trigger_t"] if t.get("trigger_t") is not None else t["t_in"])


def delta_ok(t):
    w = t.get("weather_trig") or {}
    d = w.get("delta")
    if d is None:
        d = t.get("delta_in")
    try:
        return abs(float(d)) >= MIN_DELTA - 1e-9
    except (TypeError, ValueError):
        return True


# ── the scenario items: each is coarse, known at the trigger, and makes sense for an option buyer ───────────────────
TOD_CUTS = (11 * 3600 + 30 * 60, 13 * 3600 + 30 * 60)


def raw(day, t):
    """the raw values the items are cut from, read once per trade: all known at the trigger."""
    w = t.get("weather_trig") or {}
    er = w.get("er_day")
    rw = w.get("regime_with")
    return {"exp": day in EXPIRY, "sod": sod(trig_of(t)), "er": None if er is None or er != er else float(er),
            "rw": None if rw is None else bool(rw), "rr": t.get("rr") or "?"}


def item(name, x, er_cut=0.10, tod_cuts=TOD_CUTS):
    if name == "exp":                       # expiry day or not (theta and gamma are another world on expiry day)
        return "E" if x["exp"] else "N"
    if name == "tod":                       # morning / midday / afternoon, by the trigger clock
        return "am" if x["sod"] < tod_cuts[0] else ("mid" if x["sod"] < tod_cuts[1] else "pm")
    if name == "half":                      # before / after 12:30
        return "h1" if x["sod"] < 12 * 3600 + 30 * 60 else "h2"
    if name == "er":                        # the day's range efficiency so far: low = a two-way day, high = a one-way day
        return "na" if x["er"] is None else ("lo" if x["er"] < er_cut else "hi")
    if name == "rw":                        # the trade is with / against the engine's regime call
        return "na" if x["rw"] is None else ("with" if x["rw"] else "agst")
    if name == "side":
        return x["rr"]
    raise KeyError(name)


def cell(cells, day, t, **kw):
    x = raw(day, t)
    return tuple(item(c, x, **kw) for c in cells)


# ── the record of every book, built once from the same trade dicts the account simulator uses ──────────────────────
_BASE = []
_REC = {}


def base_records():
    """[(day, book, group, raw items, ret_pct, occasion)] for every copyable trade of every book (accounts left out)."""
    if not _BASE:
        B = lab.books_by_day()
        for day in DAYS:
            for book, v in B[day].items():
                if (_bt().get(book) or {}).get("family") == "account":
                    continue
                g = group(book)
                for t in v["trades"]:
                    if t.get("entry") is None or t.get("exit") is None or t.get("t_in") is None or t.get("ret_pct") is None:
                        continue
                    if not delta_ok(t):
                        continue
                    _BASE.append((day, book, g, raw(day, t), float(t["ret_pct"]), (day, t.get("rr"), int(trig_of(t) // 300))))
    return _BASE


def records(cells, **kw):
    """[(day, book, group, cell, ret_pct, occasion)]"""
    key = (tuple(cells), tuple(sorted(kw.items())))
    if key not in _REC:
        _REC[key] = [(d, b, g, tuple(item(c, x, **kw) for c in cells), r, o) for d, b, g, x, r, o in base_records()]
    return _REC[key]


def T(min_n=5, min_days=3, mean_pos=True, median_day_pos=True, min_wr=None, min_mean=0.0, name=None):
    return {"min_n": min_n, "min_days": min_days, "mean_pos": mean_pos, "median_day_pos": median_day_pos, "min_wr": min_wr,
            "min_mean": min_mean,
            "name": name or f"n>={min_n},d>={min_days}{f',mean>{min_mean:g}' if mean_pos else ''}{',medday>0' if median_day_pos else ''}"
                            f"{f',wr>={min_wr}' if min_wr else ''}"}


T1 = T(5, 3)                # the charter's example: >= 5 trades on >= 3 days, positive mean, positive median day


def _mean(v):
    return sum(v) / len(v)


def _median(v):
    v = sorted(v)
    k = len(v)
    return v[k // 2] if k % 2 else 0.5 * (v[k // 2 - 1] + v[k // 2])


def stats(by_day, occ=None):
    """by_day = {day: [ret, ...]} of one book-or-group in one cell on the earlier days; occ = set of occasions."""
    if not by_day:
        return None
    rets = [r for v in by_day.values() for r in v]
    return {"n": len(rets), "n_occ": len(occ) if occ is not None else len(rets), "days": len(by_day), "mean": _mean(rets),
            "wr": sum(r > 0 for r in rets) / len(rets),
            "med_day_sum": _median([sum(v) for v in by_day.values()]),
            "med_day_mean": _median([_mean(v) for v in by_day.values()])}


def passes(st, test, pooled=False):
    """True / False, or None when the record is too thin to judge (fewer trades or days than the test asks)."""
    if st is None:
        return None
    n = st["n_occ"] if pooled else st["n"]
    if n < test["min_n"] or st["days"] < test["min_days"]:
        return None
    if test["mean_pos"] and not st["mean"] > test.get("min_mean", 0.0):
        return False
    if test["median_day_pos"] and not (st["med_day_mean"] if pooled else st["med_day_sum"]) > 0:
        return False
    if test["min_wr"] is not None and st["wr"] < test["min_wr"]:
        return False
    return True


_IDX = {}


def index(cells, evidence="book", **kw):
    """{(unit, cell): {day: ([rets], {occasions})}} for every book (evidence='book') or signal group."""
    key = (tuple(cells), evidence, tuple(sorted(kw.items())))
    if key not in _IDX:
        acc = {}
        for d, book, g, c, r, occ in records(cells, **kw):
            e = acc.setdefault((book if evidence == "book" else g, c), {}).setdefault(d, ([], set()))
            e[0].append(r)
            e[1].add(occ)
        _IDX[key] = acc
    return _IDX[key]


def record(unit, c, day, cells, evidence="book", lookback=None, **kw):
    """the stats of one unit in one cell on the days BEFORE `day` (None if it never traded there)."""
    prior = [d for d in DAYS if d < day]
    if lookback:
        prior = prior[-lookback:]
    e = index(cells, evidence, **kw).get((unit, c)) or {}
    bd = {d: e[d][0] for d in prior if d in e}
    occ = set().union(*[e[d][1] for d in prior if d in e]) if bd else set()
    return stats(bd, occ)


_VC = {}


def verdicts(day, cells, test, evidence="book", lookback=None, **kw):
    """{(unit, cell): True|False|None} from the days BEFORE `day` only. unit = book name or group name."""
    key = (day, tuple(cells), test["name"], evidence, lookback, tuple(sorted(kw.items())))
    if key not in _VC:
        _VC[key] = {k: passes(record(k[0], k[1], day, cells, evidence, lookback, **kw), test, pooled=(evidence != "book"))
                    for k in index(cells, evidence, **kw)}
    return _VC[key]


def make_admit(day, cells, test, mode="add", evidence="book", lookback=None, log=None, **kw):
    """mode 'pure'   : every book, c20 included, needs a PASS in the cell (no record = no trade).
       mode 'add'    : the five c20 books always trade (as today); every other book needs a PASS.
       mode 'addveto': as 'add', and a c20 book is refused in a cell where its record is judged and FAILS.
       mode 'veto'   : only the c20 refusal of 'addveto' (use with members = the c20 pool)."""
    V = verdicts(day, cells, test, evidence, lookback, **kw)

    def admit(trig, m, t, taken, books):
        book = m["book"]
        c = cell(cells, day, t, **kw)
        v = V.get((book if evidence == "book" else group(book), c))
        if book in C20 and mode != "pure":
            ok = not (mode in ("addveto", "veto") and v is False)
        else:
            ok = v is True
        if log is not None:
            log.append((day, book, c, v, ok))
        return None if ok else f"selector: {book} has no passing record in {c}"
    return admit


_REG = []


def account2(members, admit=None, days=None, takeover=False):
    """lab.account with one addition: members may carry "tier" (1 = main family, 2 = filler) and, with takeover=True,
    a tier-1 trigger sells a held tier-2 trade at its bid one second later and takes the account (docs/65), priced from
    fastlab's per-second quotes (quotes.py). The engine's own offline twin does the work, as in lab.account.
    16 Nov has no per-second quotes yet: there a tier-1 trigger that meets a held filler is lost (counted occupied)."""
    import warnings
    from apex.conductor import account_sim as sim
    from apex.engine import rules as _rules
    import quotes
    if not _REG:
        _REG.append(dict(_rules.register_rules()))
    B = lab.books_by_day()
    ms = lab._members(members)
    order = {m["book"]: i for i, m in enumerate(ms)}
    out = {}
    for day in (days or DAYS):
        if day not in B:
            raise ValueError(f"{day} is not a discovery session")
        books = {n: {"trades": v["trades"]} for n, v in B[day].items()}
        pa = (lambda held, when, day=day: quotes.bid_at(day, held, when + 1.0)) if takeover else None
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            out[day] = sim.simulate_day(day, books, ms, order, reg=_REG[0], admit=admit(day) if admit else None, price_at=pa)
    return out


def tiered(members):
    """the c20 books as tier 1, every other member as a tier-2 filler."""
    return [{"book": b} if b in C20 else {"book": b, "tier": 2} for b in members]


def run(members, cells=("exp", "tod"), test=T1, mode="add", evidence="book", lookback=None, days=None, log=None, takeover=False, **kw):
    """the walk-forward: the verdicts for day d come from the days before d only."""
    mem = tiered(members) if takeover else members
    return account2(mem, lambda day: make_admit(day, cells, test, mode, evidence, lookback, log, **kw), days, takeover)


def line(tag, res, base=None):
    s = lab.summary(res)
    txt = (f"{tag:46s} sum {s['sum_pct']:+8.1f}  ex-best {s['sum_without_best_day']:+7.1f}  up {s['days_up']:2d}/{s['days']}  worst {s['worst_day']:+6.1f}  "
           f"tr {s['trades']:3d}  W {s['winners']:3d} L {s['losers']:3d}")
    if base is not None:
        c = lab.compare(res, base, show=False)
        txt += f"  | vs base {c['sum_diff']:+7.1f}  better {c['better']:2d} worse {c['worse']:2d}  p {c['p_signflip']:.3f}"
        nc = sum(1 for d in res for t in res[d]["trades"] if t["src"] not in C20)
        txt += f"  non-c20 tr {nc}  take-overs {sum(res[d]['counts'].get('takeover', 0) for d in res)}"
    return txt


if __name__ == "__main__":
    base = lab.account()
    print(line("baseline (the live account)", base))
