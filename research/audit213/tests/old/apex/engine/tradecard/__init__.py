"""13 Dec (owner: "ask those 5 agents to beautifully design the live trade panel ... Give proper commentary as to what
are the chances of the trade to run and win"; report 131, section 15). The card of the held trade.

DISPLAY ONLY. Nothing here is read by any book, entry, exit or the account. Report 131 found that open-interest money
follows the index and that no entry rule built from it removed losers without removing winners on both sets of days,
so the card never says buy, hold or sell. It says three honest things:
  1. the chance, from the two numbers that were checked: the book's own counted record at entry, and while the trade
     is held the in-trade chance of ending in profit (apex/engine/winchance.py, report 130);
  2. what each of five desks sees in the money map now (stat, futures, writer, dealer, flow: the five specialists'
     own card.py, copied unchanged), in plain sentences;
  3. beside every reading, what the account's 257 past trades entered in the same state did, losers first, on the
     discovery days (to 20 Nov) and the held-back days (after) separately, with a plain verdict against the account's
     ordinary record. records.json holds those counts (research/oiregime13dec/card_recheck.py recounts them).

Tracker keeps the few numbers of the earlier minutes the desks need (5, 15, 30 minutes back). build() makes the card."""
import json
import os

from . import stat as _stat, futures as _fut, writer as _wri, dealer as _dea, flow as _flo

DESKS = (("stat", _stat), ("futures", _fut), ("writer", _wri), ("dealer", _dea), ("flow", _flo))
BOOKS = _stat.BOOKS
MIN_N = 8          # a record is judged only with at least this many trades in each set of days
MIN_GAP = 10.0     # and a losers' share at least this many in 100 away from the account's, the same way in both sets
_REC = None


def records():
    global _REC
    if _REC is None:
        try:
            with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "records.json"), encoding="utf-8") as f:
                _REC = json.load(f)
        except (OSError, ValueError):
            _REC = {}
    return _REC


def summary_of(view):
    """the few numbers of one minute's money map that the desks ask for again 5, 15 and 30 minutes later"""
    try:
        c, p = view["call"], view["put"]
        return {"F": view["F"], "cp": c["pnl_cr"], "pp": p["pnl_cr"], "co": c["near_oi"], "po": p["near_oi"],
                "mp": view["maxpain"], "cw": (view.get("cwall") or {}).get("k"), "pw": (view.get("pwall") or {}).get("k")}
    except (KeyError, TypeError):
        return None


class Tracker:
    """the earlier minutes of one day, and the readings as they stood when the present trade was entered"""

    def __init__(self, day):
        self.day = day
        self.hist = {}                # minute -> summary
        self.key = None               # the held trade the entry readings belong to
        self.entry = None             # {"m", "late", "bins": {(desk, id): bin}}

    def note(self, view):
        if not view or not view.get("ok"):
            return
        s = summary_of(view)
        if s is None:
            return
        m = int(view["m"])
        self.hist[m] = s
        for k in [k for k in self.hist if k < m - 40]:
            del self.hist[k]

    def prev(self, m):
        return {d: self.hist.get(int(m) - d) for d in (5, 15, 30)}


def _verdict(b, base):
    """one of "more", "fewer", "split", "thin", "same": this bin's losers against the account's ordinary record"""
    if not b or not base:
        return "thin"
    d, h = b["disc"], b["held"]
    if d[0] < MIN_N or h[0] < MIN_N:
        return "thin"
    gd = 100.0 * d[1] / d[0] - 100.0 * base["disc"][1] / base["disc"][0]
    gh = 100.0 * h[1] / h[0] - 100.0 * base["held"][1] / base["held"][0]
    if gd >= MIN_GAP and gh >= MIN_GAP:
        return "more"
    if gd <= -MIN_GAP and gh <= -MIN_GAP:
        return "fewer"
    if (gd >= MIN_GAP and gh <= -MIN_GAP) or (gd <= -MIN_GAP and gh >= MIN_GAP):
        return "split"
    return "same"


VERDICT_WORDS = {"more": "more losers than usual on both sets of days", "fewer": "fewer losers than usual on both sets of days",
                 "split": "the two sets of days disagree", "thin": "too few trades to say",
                 "same": "no different from the account's usual record"}


def _bin(x):
    return "none" if x is None or str(x) == "None" else str(x)


def desk_readings(view, prev, trade):
    """every desk's readings now: [(desk, title, [reading, ...])]; a desk that fails gives an empty list"""
    out = []
    for name, mod in DESKS:
        try:
            rs = mod.readings(view or {}, prev or {}, trade or {}) or []
        except Exception:
            rs = []
        out.append((name, getattr(mod, "TITLE", name), rs))
    return out


def _in10(a, n):
    return min(max(int(round(10.0 * a / n)), 0), 10) if n else None


def headline(trade, chance=None, gain_pct=None, held_s=None):
    """the answer to "what are the chances": the book's own count at entry; the in-trade count once it is a minute old.
    13 Dec (owner: "the win chance is not being displayed immediately"): `chance` carries a number from the first
    second. chance["source"] says which count it is: "book record" (this book's counted share of winners, shown until
    the trade is a minute old or when there is no in-trade table), "account record" (a book with no count of its own)
    or "in-trade count". chance["label"] is the heading to print over it."""
    R = records()
    key = _stat.book_key(trade.get("book"))
    name = BOOKS.get(key, "This book")
    run = (R.get("run") or {}).get(key) or (R.get("run") or {}).get("all")
    out = {"book": name, "big": None, "lines": [], "chance": None, "run": None, "chance_source": None,
           "gain_pct": gain_pct, "held_min": int(held_s // 60) if held_s is not None else None,
           "band": (chance or {}).get("band") if (held_s is not None and held_s >= 60) else None}
    if (chance or {}).get("method") == "summit_net_v1":
        out.update(net_odds=chance, chance=chance, chance_source=chance["source"],
                   big="See the position above for the current estimate after costs.",
                   lines=["The desk readings below are separate observations."])
        return out
    at_entry = None                   # the number of the first minute: the counted share that ended in profit
    if run:
        lost, small, ran = (run["disc"][i] + run["held"][i] for i in range(3))
        n = lost + small + ran
        out["run"] = {"n": n, "lost": lost, "small": small, "ran": ran, "counted": bool(key)}
        who = f"{name} trade" if key else "The account's four books together"
        rec = (f"{who}: of its {n} counted trades, {lost} lost and {small + ran} ended in profit "
               f"(about {_in10(lost, n)} in 10 lost).")
        won = small + ran
        if n:
            at_entry = {"p": round(100.0 * won / n, 1), "n": n, "won": won, "source": "book record" if key else "account record"}
        runl = (f"Of the {won} that ended in profit, {ran} closed at +10 % or more (a trade that ran) and {small} were "
                f"small wins. So about {_in10(ran, n)} in 10 of all its trades ran.") if won else ""
    else:
        rec, runl = "No counted record for this book yet.", ""
    if at_entry is None and (chance or {}).get("book_n") and chance.get("book_won") is not None:
        at_entry = {"p": round(100.0 * chance["book_won"] / chance["book_n"], 1), "n": chance["book_n"],
                    "won": chance["book_won"], "source": "book record"}        # no card record: the in-trade table's own count
    words, k = _stat.chance_words((chance or {}).get("p"), ((chance or {}).get("band") or {}).get("happened"))
    if chance and words and held_s is not None and held_s >= 60 and gain_pct is not None:
        out["chance"] = {"p": chance.get("p"), "k10": k, "words": words, "source": "in-trade count",
                         "label": "Chance of ending in profit, counted now"}
        out["chance_source"] = "in-trade count"
        out["big"] = (f"Now {gain_pct:+.1f} % after {int(held_s // 60)} min. Of past {name} trades standing at about this gain "
                      f"after about this long, about {k} in 10 ended in profit: {words}.")
        b = chance.get("band")
        if b:
            out["lines"].append(f"Checked on days the table had not seen: when it said {b['lo']} to {b['hi']} in 100, "
                                f"{b['happened']:.0f} in 100 ended in profit ({b['n']} readings).")
        out["lines"].append(rec)
        if runl:
            out["lines"].append(runl)
        out["lines"].append("This is a count, not an instruction. Selling because the number was low lost money when it was "
                            "tested (report 130): about 1 trade in 4 that fell to 25 in 100 or lower still ended in profit.")
    else:
        if at_entry:
            w0, k0 = _stat.chance_words(at_entry["p"])
            who0 = "this book's" if at_entry["source"] == "book record" else "the account's"
            out["chance"] = dict(at_entry, k10=k0, words=w0,
                                 label=f"Chance at entry: {who0} own record, {at_entry['won']} of {at_entry['n']} ended in profit")
            out["chance_source"] = at_entry["source"]
        out["big"] = rec
        if runl:
            out["lines"].append(runl)
        out["lines"].append(f"Nothing known at the moment of entry has told the winners from the losers better than this one "
                            f"count (checked on {R.get('days', 37)} taped days, reports 130 and 131).")
        out["lines"].append("The in-trade count starts once the trade is a minute old." if held_s is None or held_s < 60
                            else "There is no in-trade count for this trade, so the record at entry stays.")
    return out


def build(view, tracker, trade, chance=None, gain_pct=None, held_s=None, entry_m=None, leaders=None):
    """the whole card as plain data for the page. trade = {"side", "strike", "entry", "book", "key", "time_in"}"""
    R = records()
    base = R.get("base")
    if not view or not view.get("ok"):
        return {"ok": True, "held": True, "ready": False, "trade": trade, "leaders": leaders,
                "headline": headline(trade, chance, gain_pct, held_s),
                "why": "The desks' pictures need the first open-interest reading of the session."}
    now = desk_readings(view, tracker.prev(view["m"]), trade)
    if tracker.key != trade.get("key"):                  # a new trade: its readings now are the readings at entry
        tracker.key = trade.get("key")
        tracker.entry = {"m": int(view["m"]), "t": view.get("t"),
                         "late": bool(entry_m is not None and int(view["m"]) > int(entry_m)),
                         "bins": {(d, r.get("id")): _bin(r.get("bin")) for d, _, rs in now for r in rs}}
    ent = tracker.entry
    desks, tally = [], {"more": 0, "fewer": 0, "rest": 0, "read": 0}
    for d, title, rs in now:
        dr = ((R.get("desks") or {}).get(d) or {}).get("readings") or {}
        rows = []
        for r in rs:
            rec = dr.get(r.get("id")) or {}
            b_now = _bin(r.get("bin"))
            b_in = ent["bins"].get((d, r.get("id")), b_now)
            cell = (rec.get("bins") or {}).get(b_in)
            v = _verdict(cell, base) if b_in != "none" else "thin"
            if b_in != "none" and cell:
                tally["read"] += 1
                tally["more" if v == "more" else "fewer" if v == "fewer" else "rest"] += 1
            order = [_bin(x) for x in rec.get("order") or []]
            rows.append({"id": r.get("id"), "title": r.get("title"), "value": r.get("value"), "says": r.get("says"),
                         "bin": b_now, "bin_in": b_in, "moved": b_now != b_in,
                         "label_in": (cell or {}).get("label") or "no reading yet",
                         "label_now": ((rec.get("bins") or {}).get(b_now) or {}).get("label") or "no reading yet",
                         "steps": [{"label": (rec["bins"].get(x) or {}).get("label") or x, "in": x == b_in, "now": x == b_now}
                                   for x in order if x != "none" and x in (rec.get("bins") or {})],
                         "disc": (cell or {}).get("disc"), "held": (cell or {}).get("held"),
                         "verdict": v, "verdict_words": VERDICT_WORDS[v], "note": rec.get("note"), "how": rec.get("how")})
        desks.append({"desk": d, "title": title, "readings": rows})
    if tally["read"]:
        summ = (f"Of the {tally['read']} desk records that could be read for this trade: {tally['more']} had more losers than "
                f"the account's usual record on both sets of days, {tally['fewer']} had fewer on both, and {tally['rest']} were "
                "no different, disagreed between the two sets, or were too thin to say. Across all 62 states the desks "
                "count, 1 passes the 'more losers' bar and none the 'fewer' bar; shuffling winners and losers at random "
                "passes 1.5 on average, so even that one is not evidence. No desk's record picked winners at entry "
                "(report 131).")
    else:
        summ = "No desk record could be read for this trade yet."
    F = view.get("F")
    cw, pw = view.get("cwall") or {}, view.get("pwall") or {}
    side, k, e = trade.get("side"), trade.get("strike"), trade.get("entry")
    own_be = None
    row = next((x for x in view.get("rows") or () if x.get("k") == k), None)
    cost = ((row or {}).get("c" if side == "CE" else "p") or {}).get("cost")
    try:
        own_be = (k + e) if side == "CE" else (k - e)
        sell_be = (k + cost) if side == "CE" else (k - cost)
        sell_be = sell_be if sell_be == sell_be else None
    except TypeError:
        sell_be = None
    return {"ok": True, "held": True, "ready": True, "t": view.get("t"), "m": view.get("m"), "trade": trade, "leaders": leaders,
            "headline": headline(trade, chance, gain_pct, held_s),
            "summary": summ, "tally": tally,
            "entry": {"t": ent.get("t"), "late": ent.get("late")},
            "ruler": {"F": F, "maxpain": view.get("maxpain"), "cwall": cw.get("k"), "pwall": pw.get("k"),
                      "own_be": own_be, "sell_be": sell_be, "strike": k, "side": side,
                      "f5": (F - tracker.prev(view["m"])[5]["F"]) if tracker.prev(view["m"])[5] else None,
                      "f15": (F - tracker.prev(view["m"])[15]["F"]) if tracker.prev(view["m"])[15] else None,
                      "f30": view.get("f30")},
            "base": base, "fresh": _stat.freshness(view), "desks": desks,
            "foot": "A record, not an instruction. Every count is of the account's 257 past trades entered in the same state "
                    "(losers first): the first set is the days to 20 Nov, the second the days after, which the cut points "
                    "never saw. Open-interest money follows the index; it did not lead it on 37 recorded days."}


FLAT = {"ok": True, "held": False}
