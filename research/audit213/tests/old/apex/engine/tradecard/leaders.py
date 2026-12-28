"""13 Dec (owner: "Whenever a live trade is taken, I want to also understand what is the standing of that day's 3 top
leader books wrt the trade taken"). The day's three best books, and where each stands against the account's trade.

DISPLAY ONLY. Nothing here is read by any book, entry, exit or the account.

"Top" = the highest profit so far TODAY AFTER COSTS (24 Dec: bought at the offer, sold at the bid, charges off; on the
last traded price the wrong book was first on 33 of 45 days): the sum of the book's closed trades' returns plus the open trade's return when it holds one. Ties go to the book with fewer losers,
then by name. A book that has not traded today ranks after every book that has.
"Standing" = with (holding the same side as the account's trade), against (holding the other side) or flat.

top_books() is pure: plain rows in, plain data out, no file, no clock, never raises. from_engine() is the only part
that touches the engine: it reads each book's `pos` and `trades` (apex/engine/paper.py Book) into those plain rows on
the engine's own thread, keeping each book's closed-trade sums until its number of trades changes."""

from ... import book_names
from ..truefill import after_costs

NAMES = {b: book_names.short(b) for b in ("ts_c20_9y", "apex_edge", "spot_orb45", "noise_brk")}     # the four of 13 Dec
NOT_A_VOICE = ("futures_only", "random_entry", "premium_momentum", "RAW", "edge_clock", "summit_turn")
LEADER_MARK = "c20_9"       # the Leader family as report 128 counts it (research/books12dec/report_pdf.py fam())
_SIDES = {"CE": "CE", "C": "CE", "CALL": "CE", "PE": "PE", "P": "PE", "PUT": "PE"}


def _num(x):
    """a finite float, or None"""
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if v == v and v not in (float("inf"), float("-inf")) else None


def _int(x):
    v = _num(x)
    return int(v) if v is not None and v > 0 else 0


def _side(x):
    return _SIDES.get(str(x).strip().upper()) if x is not None else None


def family_of(key):
    k = str(key)
    if LEADER_MARK in k:
        return "Leader"
    if k.startswith(("apex_edge", "edge_")):
        return "Pullback"
    if k.startswith("spot_orb"):
        return "Opening range"
    if k == "noise_brk" or k == "ec_noise_brk":
        return "Breakout"
    return None


def is_voice(key):
    """a book with its own entries: not an account (conductor...), not a control, not a what-if copy"""
    k = str(key)
    return not (k.startswith(("conductor", "trial_")) or k in NOT_A_VOICE or k.endswith("#cf"))


def _rows(books):
    if isinstance(books, dict):
        for k, r in books.items():
            if isinstance(r, dict):
                yield (r if r.get("key") is not None else dict(r, key=k))
    elif isinstance(books, (list, tuple)):
        for r in books:
            if isinstance(r, dict) and r.get("key") is not None:
                yield r


def _open(pos):
    """the open trade's return in 100 on the price paid, or None"""
    opn = _num(pos.get("open_pnl_pct"))
    if opn is None:
        e, l = _num(pos.get("entry")), _num(pos.get("last"))
        opn = 100.0 * (l / e - 1.0) if e and l is not None else None
    return opn


def _day(r):
    """the day so far: closed trades summed, plus the open trade at its last price"""
    return -_rank_key(r)[1]


def _rank_key(r):
    """(has not traded, minus the day's profit, losers, name). The plain-typed rows from_engine() makes take the short
    way; anything else is read with care."""
    k = r.get("_k")                              # a flat book's key, kept by from_engine() until it trades again
    if k is not None:
        return k
    c, n, lost, k, p = r.get("pnl_pct"), r.get("trades"), r.get("lost"), r.get("key"), r.get("pos")
    if type(c) is not float or not -1e12 < c < 1e12:
        c = _num(c) or 0.0
    if type(n) is not int or n < 0:
        n = _int(n)
    if type(lost) is not int or lost < 0:
        lost = _int(lost)
    held = False
    if p and type(p) is dict:
        sd = p.get("side")
        if sd == "CE" or sd == "PE" or _side(sd):
            held = True
            o = p.get("open_pnl_pct")
            if type(o) is not float or not -1e12 < o < 1e12:
                o = _open(p) or 0.0
            c += o
    return (not (held or n > 0), -round(c, 1), lost, k if type(k) is str else str(k))


def _one(r, t_side, now_s):
    key = str(r.get("key"))
    n, lost, won = _int(r.get("trades")), _int(r.get("lost")), _int(r.get("won"))
    last = r.get("last") if isinstance(r.get("last"), dict) else None
    if last is not None:
        last = {"side": _side(last.get("side")), "pnl_pct": _num(last.get("pnl_pct")), "t_out": last.get("t_out")}
    pos = r.get("pos") if isinstance(r.get("pos"), dict) else None
    side = _side(pos.get("side")) if pos else None
    stance, since, held, opn = "flat", (last or {}).get("t_out"), None, None
    if side is not None:
        stance = "flat" if t_side is None else "with" if side == t_side else "against"
        since = pos.get("since")
        held = _num(pos.get("held_min"))
        if held is None and now_s is not None and _num(pos.get("t_in")) is not None:
            held = max(0.0, (now_s - _num(pos.get("t_in"))) / 60.0)
        opn = _open(pos)
    name = r.get("name") or book_names.name(key)
    return {"rank": None, "key": key, "name": str(name), "family": family_of(key),
            "day_pnl_pct": _day(r) + 0.0, "trades": n, "lost": lost, "won": won,
            "stance": stance, "side": side, "since": since,
            "held_min": round(held, 1) if held is not None else None,
            "open_pnl_pct": round(opn, 1) if opn is not None else None,
            "last": last, "is_account": bool(r.get("is_account")), "is_source": False}


def _first(x):
    return x[0]


def top_books(books, trade, n=3, family=None):
    """books = [{"key", "name"?, "pnl_pct" (closed trades today, summed), "trades", "lost", "won",
                 "pos": {"side", "since", "held_min"|"t_in", "open_pnl_pct"|("entry", "last")} | None,
                 "last": {"side", "pnl_pct", "t_out"} | None, "is_account"?}, ...]  (or {key: row});
    trade = {"side": "CE"|"PE", "book"?: the book that gave the account's trade, "now_s"?}.
    family="leader" keeps only the Leader (c20_9) family. Never raises."""
    try:
        want = max(0, int(n))
    except (TypeError, ValueError):
        want = 3
    lead = str(family or "").strip().lower() in ("leader", "leaders", "c20", "leader family")
    scope = "Leader family" if lead else "all books"
    out = {"n": want, "scope": scope, "counted": 0, "traded": 0, "note": "", "books": []}
    try:
        tr = trade if isinstance(trade, dict) else {}
        t_side, src, now_s = _side(tr.get("side") or tr.get("rr")), tr.get("book"), _num(tr.get("now_s"))
        keyed = []
        for r in _rows(books):
            if lead and LEADER_MARK not in str(r.get("key")):
                continue
            try:
                keyed.append((_rank_key(r), r))
            except Exception:
                continue
        keyed.sort(key=_first)
        traded = sum(1 for k, _ in keyed if not k[0])
        # 13 Dec (owner: "other books and shadow books who have won more on that day. Their top 3 leaders"): the three
        # shown are OTHER books; the book that gave the trade is reported beside them with its own place in the day
        top, own = [], None
        for i, (k, r) in enumerate(keyed):
            if src is not None and str(r.get("key")) == str(src):
                own = _one(r, t_side, now_s)
                own["rank"], own["is_source"] = i + 1, True
                continue
            if len(top) < want:                  # only the few that are shown are built in full
                x = _one(r, t_side, now_s)
                x["rank"], x["is_source"] = i + 1, False
                top.append(x)
            elif own is not None or src is None:
                break
        out.update(counted=len(keyed), traded=traded, books=top, own=own,
                   note=_note(top, len(keyed), traded, want, scope, t_side))
    except Exception as e:                       # a display reading must never stop the engine's second
        out["note"] = "The day's top books could not be read (%s)." % type(e).__name__
    return out


def _note(top, counted, traded, want, scope, t_side):
    if not counted:
        return "No books to rank yet."
    what = "Leader-family books" if scope == "Leader family" else "books"
    if not top:
        return "%d %s ranked." % (counted, what)
    if not traded:
        return "None of the %d %s has traded today yet, so there is no top book to show." % (counted, what)
    s = "The %d other %s with the most profit after costs so far today, of %d (open trades counted at the last price)" % (len(top), what, counted)
    if traded < len(top):
        s = ("Only %d of the %d %s %s traded today; the rest shown have not traded" %
             (traded, counted, what, "has" if traded == 1 else "have"))
    if t_side is None:
        return s + "; the account's trade has no side to compare with."
    w = sum(1 for x in top if x["stance"] == "with")
    a = sum(1 for x in top if x["stance"] == "against")
    s += ": %d with the account's trade, %d against, %d flat." % (w, a, len(top) - w - a)
    if scope == "all books" and len(top) > 1 and all(x["family"] == "Leader" for x in top):
        s += " All are Leader-family books (the same entries with different exits)."
    return s


# ── the engine's side ────────────────────────────────────────────────────────────────────────────────────────────────
def _closed(trades, day=None):
    pnl, lost, won = 0.0, 0, 0
    for t in trades:
        r = _num(after_costs(t, day)) if day else None
        if r is None:                            # no saved quote: the rule price
            r = _num(t.get("ret_pct")) or 0.0
        pnl += r
        if r > 0:
            won += 1
        else:
            lost += 1
    lt = trades[-1] if trades else None
    last = {"side": lt.get("rr"), "pnl_pct": _num(lt.get("ret_pct")), "t_out": lt.get("time_out")} if lt else None
    return {"pnl_pct": pnl, "trades": len(trades), "lost": lost, "won": won, "last": last}


_ACCT = {}


def _account_books(day):
    a = _ACCT.get(day)
    if a is None:
        try:
            from .. import conductor
            a = frozenset(conductor.account_books(day))
        except Exception:
            a = frozenset(NAMES)
        _ACCT.clear()
        _ACCT[day] = a
    return a


def from_engine(engine, now_s=None, cache=None):
    """the plain rows top_books() wants, from engine.books ({name: paper.Book}: .pos dict or None, .trades list of
    closed-trade dicts). Left out: the account itself (engine.champion), the other accounts (conductor...), the
    control books and what-if copies. `cache` = a dict the caller keeps for the day ({name: (n_trades, row)}); the
    rows it holds are handed out again, so a caller must not write to them."""
    rows = []
    try:
        books = getattr(engine, "books", None) or {}
        champ = getattr(engine, "champion", None)
        day = str(getattr(engine, "day", ""))
        acct = _account_books(day)
        for name, b in list(books.items()):
            try:
                tr = getattr(b, "trades", None) or ()
                hit = cache.get(name) if cache is not None else None
                if hit is None or hit[0] != len(tr):
                    if name == champ or not is_voice(name):
                        hit = (len(tr), None)
                    else:
                        row = dict(_closed(tr, day), key=name, is_account=name in acct, pos=None)
                        row["_k"] = _rank_key(row)
                        hit = (len(tr), row)
                    if cache is not None:
                        cache[name] = hit
                row = hit[1]
                if row is None:
                    continue
                p = getattr(b, "pos", None)
                if p and p.get("rr"):
                    t_in, e, l = _num(p.get("t_in")), _num(p.get("entry")), _num(p.get("last"))
                    row = dict(row, _k=None, pos={"side": p.get("rr"), "since": p.get("time_in"),
                                                  "open_pnl_pct": (100.0 * (l / e - 1.0) if l is not None else 0.0) if e else None,
                                                  "held_min": (max(0.0, (now_s - t_in) / 60.0)
                                                               if now_s is not None and t_in is not None else None)})
                rows.append(row)
            except Exception:
                continue
    except Exception:
        pass
    return rows
