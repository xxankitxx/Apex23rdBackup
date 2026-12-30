"""24 Dec: the daily live scorecard. Read-only, run after the close:

    py -3.13 -m apex.conductor.scorecard [DAY] [--data DIR] [--no-save | --after-close | --interim]

--after-close is the launcher's post-shutdown review. It also writes the session
analysis, continuity records and compact Progress dashboard under conductor/evolution.

DAY defaults to the latest day the live account has a journal for. It reads the accounts' journals
data/paper/<account>_<DAY>.jsonl (and data/learning/days.jsonl for the turned-away signals), prints a plain-language
scorecard and saves it as data/conductor/scorecards/scorecard_<DAY>.md and .json.

Importing this module does not load the engine or config. A review reads the calendar from config.
The data folder is --data, else APEX_DATA, else the loaded config or <repo>/data. The plain ledger
writes its dated scorecard, round settings record and read_days.json: the
totals of the earlier days' journals, so that a finished day is read once and not again every evening. A journal whose
size or time changed, or any change of this file, is read afresh; deleting read_days.json is always safe.

What the figures mean
- From TRUE_FILL_FROM the accounts book order-book prices less charges: an exit line carries net_rs. A trade's result is
  net_rs; when an exit line lacks it the result is the change in the capital column and the trade is marked estimated.
- Before TRUE_FILL_FROM the journals hold rule prices with no charges. Those days are never added to the running
  record; they are shown in their own block with that label.
- Every day starts from START_CAPITAL (config.START_CAPITAL, fresh each day), so "compounded" multiplies the days'
  end-of-day ratios from one lakh.
- "Best point" and "given back" are rule-price figures, from the once-a-minute "path" lines the accounts write while
  holding (from 24 Dec), a best_prem on the exit line, or the best price an exit reason names ("from best 68.00").
  Without any of them the scorecard says "not recorded". A higher price in the last minute before an exit can be missed.
- The cost table: "at rule prices" is pnl_rs (the rule's own entry and exit prices on the units the account really
  held); charges are fees_rs; "order-book fills" is the rest of the way to net_rs. A plus means the account did better
  than the rule price. An exit line without fees_rs or net_rs gives only the total, and the table says so.
"""
import json
import os
import re
import sys
import zlib

from apex import book_names, fsutil
from apex.conductor import rounds

START_CAPITAL = 100000.0            # mirrors config.START_CAPITAL (fresh every trading day)
TRUE_FILL_FROM = "2026-12-23"       # accounts book order-book prices less charges from this day
RECORD_FROM = "2026-12-24"          # the running record starts here
LIVE = "conductor"
BASELINE = "conductor_y23"          # the live rules as they were on 23 December
PRIMARY = (LIVE, BASELINE, "conductor_pf", "conductor_p4", "conductor_pp", "conductor_pl",
           "conductor_ee", "conductor_e50", "conductor_cp")    # 30 Dec (docs/245, docs/246)
SINCE = {"conductor_ee": "2026-12-31", "conductor_e50": "2026-12-31",     # config.EVE_FROM and CLIMB_FROM: no empty row
         "conductor_cp": "2026-12-31"}                                    # for a day before it
LABELS = {k: book_names.name(k) for k in PRIMARY}           # the one table of names, as config.PAIR_LABELS
LABELS[LIVE] = "Live account"       # its complete name carries a colon, and this one starts a sentence
MATCH_BEFORE_S, MATCH_AFTER_S = 10, 180     # a book's own trade for a signal starts within this window of it

_FILE_RE = re.compile(r"^(conductor(?:_[A-Za-z0-9]+)*|trial_[A-Za-z0-9_]+?)_(\d{4}-\d{2}-\d{2})\.jsonl$")
_DAY_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_WANTED = (b'"event": "entry"', b'"event": "exit"', b'"event": "rule_block"', b'"event": "occupied"',
           b'"event": "path"', b'"event":"entry"', b'"event":"exit"', b'"event":"rule_block"', b'"event":"occupied"',
           b'"event":"path"')
_EXIT_ONLY = (b'"event": "exit"', b'"event":"exit"')
_BEST_RE = re.compile(r"from best (\d+(?:\.\d+)?)")
_KINDS = ("entry", "exit", "rule_block", "occupied", "path")


# ── small helpers ────────────────────────────────────────────────────────────
def default_data_dir():
    env = os.environ.get("APEX_DATA")
    if env:
        return env
    # Respect a data directory already established in an embedding process.
    configured = getattr(sys.modules.get("apex.config"), "DATA_DIR", None)
    if configured:
        return str(configured)
    return os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data")


def _num(x):
    """A finite float or None (bools, strings, NaN are None)."""
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        return None
    x = float(x)
    return x if x == x and x not in (float("inf"), float("-inf")) else None


def _secs(hms):
    try:
        h, m, s = str(hms).split(":")
        return int(h) * 3600 + int(m) * 60 + int(float(s))
    except (ValueError, TypeError):
        return None


def _group_indian(n):
    s = str(int(n))
    if len(s) <= 3:
        return s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    if head:
        parts.insert(0, head)
    return ",".join(parts) + "," + tail


def rupees(x, dec=0, sign=True):
    """+₹5,083 / −₹10,586.62 (Indian grouping). None -> '-'."""
    if x is None:
        return "-"
    v = round(abs(float(x)), dec)
    whole, _, frac = f"{v:.{dec}f}".partition(".")
    neg = float(x) < 0 and v != 0
    pre = ("−" if neg else "+") if sign else ("−" if neg else "")
    return f"{pre}₹{_group_indian(whole)}{'.' + frac if frac else ''}"


def pct(x, dec=1, sign=True):
    if x is None:
        return "-"
    v = round(float(x), dec)
    if v == 0:
        v = 0.0
    s = f"{abs(v):.{dec}f}"
    return (("−" if v < 0 else "+") if sign else ("−" if v < 0 else "")) + s + " %"


def _strike(key):
    p = str(key or "").split("|")
    return f"{p[3]} {p[4]}" if len(p) >= 5 else str(key or "?")


def label(account):
    return LABELS.get(account, account)


def _order(accounts):
    accounts = set(accounts)
    return [a for a in PRIMARY if a in accounts] + sorted(accounts.difference(PRIMARY))


# ── reading ──────────────────────────────────────────────────────────────────
def list_journals(paper_dir):
    """{account: {day: path}} for the conductor / conductor_* / trial_* journals."""
    out = {}
    try:
        names = os.listdir(paper_dir)
    except OSError:
        return out
    for name in names:
        m = _FILE_RE.match(name)
        if m:
            out.setdefault(m.group(1), {})[m.group(2)] = os.path.join(paper_dir, name)
    return out


def read_journal(path, full=True, wanted=_WANTED):
    """(events, bad): the entry / exit / rule_block / occupied / path lines in file order, and the number of lines
    that could not be read. full=True parses every line (so every bad line is counted); full=False parses only lines
    that carry a wanted event, and counts a line as bad when it is not a {...} object or fails to parse."""
    events, bad = [], 0
    try:
        with open(path, "rb") as f:
            data = f.read().replace(b"\r\n", b"\n")              # the engine writes Windows line ends
    except OSError:
        return events, bad
    lines = data.split(b"\n")
    if not full:
        # Most of the run is earlier days' journals. When every line starts with { and ends with } (counted, not
        # looped over) no line can be bad unless it is one of those parsed below, so only the wanted ones are looked at.
        n = data.count(b"\n") + (0 if data.endswith(b"\n") or not data else 1)
        if (data.count(b"\n{") + data.startswith(b"{") == n
                and data.count(b"}\n") + data.endswith(b"}") == n):
            lines = _lines_with(data, wanted)
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if not (line.startswith(b"{") and line.endswith(b"}")):
            bad += 1
            continue
        if not full and not any(w in line for w in wanted):
            continue
        try:
            o = json.loads(line.decode("utf-8", "replace"))
        except ValueError:
            bad += 1
            continue
        if not isinstance(o, dict):
            bad += 1
            continue
        if o.get("event") in _KINDS:
            events.append(o)
    return events, bad


def _lines_with(data, wanted):
    """The lines of data that hold any of the wanted byte strings, in file order, each once."""
    at = {}
    for w in wanted:
        i = data.find(w)
        while i >= 0:
            a = data.rfind(b"\n", 0, i) + 1
            b = data.find(b"\n", i)
            b = len(data) if b < 0 else b
            at[a] = data[a:b]
            i = data.find(w, b)
    return [at[a] for a in sorted(at)]


def _best_from_paths(paths):
    """(best premium, time it was first seen) from a trade's path lines, or (None, None)."""
    best, at = None, None
    for p in paths:
        v = _num(p.get("best_prem"))
        if v is None:
            cands = [c for c in (_num(p.get("last")), _num(p.get("bid"))) if c is not None]
            v = max(cands) if cands else None
        if v is not None and (best is None or v > best):
            best, at = v, p.get("time")
    return best, at


def _close_trade(day, ent, ex, prev_capital, true_fill):
    entry_px, exit_px = _num((ent or {}).get("entry")), _num(ex.get("exit"))
    pnl, cap, net_rs = _num(ex.get("pnl_rs")), _num(ex.get("capital")), _num(ex.get("net_rs"))
    estimated = False
    if net_rs is not None:
        net, basis = net_rs, "net_rs"
    elif cap is not None:
        net, basis = round(cap - prev_capital, 2), "capital"
        estimated = true_fill
    elif pnl is not None:
        net, basis = pnl, "pnl_rs"
        estimated = true_fill
    else:
        net, basis, estimated = 0.0, "none", True
    ret = _num(ex.get("ret_pct"))
    if ret is None and entry_px and exit_px is not None:
        ret = round((exit_px / entry_px - 1.0) * 100.0, 3)
    t_in, t_out = (ent or {}).get("time"), ex.get("time")
    s_in, s_out = _secs(t_in), _secs(t_out)
    tr = {
        "book": ex.get("book") or (ent or {}).get("book"), "key": ex.get("key"), "strike": _strike(ex.get("key")),
        "time_in": t_in, "time_out": t_out,
        "held_s": (s_out - s_in) if s_in is not None and s_out is not None and s_out >= s_in else None,
        "entry": entry_px, "exit": exit_px, "ret_pct": ret, "pnl_rs": pnl,
        "fill_entry": _num(ex.get("fill_entry")), "fill_exit": _num(ex.get("fill_exit")),
        "fees_rs": _num(ex.get("fees_rs")), "net_rs": round(net, 2), "basis": basis, "estimated": estimated,
        "capital": cap if cap is not None else round(prev_capital + net, 2), "reason": ex.get("reason"),
        "best_prem": None, "best_time": None, "best_pct": None, "given_back_pct": None, "given_back_rs": None,
        "best_source": None, "charges_rs": None, "fills_rs": None, "cost_rs": None,
    }
    if true_fill and pnl is not None and basis != "none":       # what the way from rule prices to the account's money took
        fees = _num(ex.get("fees_rs"))
        tr["cost_rs"] = round(net - pnl, 2)
        if basis == "net_rs" and fees is not None:
            tr["charges_rs"], tr["fills_rs"] = round(-fees, 2), round(net - pnl + fees, 2)
    best, at, src = _num(ex.get("best_prem")), None, "exit line"
    pb, pat = _best_from_paths((ent or {}).get("_paths") or [])
    if pb is not None and (best is None or pb > best):
        best, at, src = pb, pat, "path lines"
    said = _BEST_RE.search(str(ex.get("reason") or ""))
    if said and entry_px and (best is None or float(said.group(1)) > best):
        best, at, src = float(said.group(1)), None, "exit reason"
    if best is not None and entry_px and exit_px is not None:
        if exit_px >= best:
            best, at = exit_px, t_out
        if entry_px > best:
            best, at = entry_px, t_in
        tr["best_prem"], tr["best_time"], tr["best_source"] = round(best, 2), at, src
        tr["best_pct"] = round((best / entry_px - 1.0) * 100.0, 2)
        tr["given_back_pct"] = round((best - exit_px) / entry_px * 100.0, 2)
        if pnl is not None and abs(exit_px - entry_px) > 1e-9:
            units = pnl / (exit_px - entry_px)
            if units > 0:
                tr["given_back_rs"] = round((best - exit_px) * units, 2)
    return tr


def account_day(path, day, full=True):
    """One account's day from its journal: closed trades, refusals, totals. A missing file gives an empty day."""
    true_fill = day >= TRUE_FILL_FROM
    events, bad = read_journal(path, full=full, wanted=_WANTED if full else _EXIT_ONLY) if path else ([], 0)
    trades, refusals, open_by_key, unclosed, repeated, last_ent = [], [], {}, 0, 0, None
    capital = START_CAPITAL
    for o in events:
        ev, key = o.get("event"), o.get("key")
        if ev == "entry":
            if key in open_by_key:
                unclosed += 1
            o["_paths"] = []
            open_by_key[key] = o
        elif ev == "path":
            if key in open_by_key:
                open_by_key[key]["_paths"].append(o)
        elif ev == "exit":
            ent, again = open_by_key.pop(key, None), trades[-1] if trades and trades[-1]["key"] == key else None
            tr = _close_trade(day, ent or (last_ent if again else None), o, capital, true_fill)
            # 23 Dec review: a process killed right after a sale was written, before its books were saved, sells the same
            # trade again after the restart. The second sale then starts from the capital the first one started from.
            if (true_fill and again and ent is None and abs(tr["capital"] - tr["net_rs"] - capital) > 0.02
                    and abs((tr["capital"] - tr["net_rs"]) - (again["capital"] - again["net_rs"])) <= 0.02):
                trades.pop()
                repeated += 1
            last_ent = ent or last_ent
            capital = tr["capital"]
            trades.append(tr)
        else:
            refusals.append(o)
    nets = [t["net_rs"] for t in trades]
    worst = min(trades, key=lambda t: t["net_rs"]) if trades else None
    return {
        "day": day, "true_fill": true_fill, "has_journal": bool(path), "bad_lines": bad,
        "trades": len(trades), "lost": sum(1 for n in nets if n < 0), "won": sum(1 for n in nets if n > 0),
        "flat": sum(1 for n in nets if n == 0), "net_rs": round(sum(nets), 2),
        "start_capital": START_CAPITAL, "end_capital": round(capital, 2),
        "estimated": sum(1 for t in trades if t["estimated"]),
        "worst_rs": worst["net_rs"] if worst else None,
        "worst": (f'{worst["time_in"] or "?"} {worst["book"]} {worst["strike"]}' if worst else None),
        "rets": [round(100 * t["net_rs"] / (t["capital"] - t["net_rs"]), 3) for t in trades if t["capital"] - t["net_rs"] > 0],
        "repeated": repeated, "still_open": len(open_by_key) + unclosed,
        "costs": _costs(trades) if true_fill else None,
        "trade_list": trades, "refusals": refusals,
    }


def _costs(trades):
    """Totals of the way from rule prices to money: rule_rs + fills_rs + charges_rs + unsplit_rs = after_rs."""
    known = [t for t in trades if t["cost_rs"] is not None]
    split = [t for t in known if t["charges_rs"] is not None]
    return {"trades": len(known), "split": len(split), "unknown": len(trades) - len(known),
            "rule_rs": round(sum(t["pnl_rs"] for t in known), 2),
            "fills_rs": round(sum(t["fills_rs"] for t in split), 2),
            "charges_rs": round(sum(t["charges_rs"] for t in split), 2),
            "unsplit_rs": round(sum(t["cost_rs"] for t in known if t["charges_rs"] is None), 2),
            "cost_rs": round(sum(t["cost_rs"] for t in known), 2),
            "after_rs": round(sum(t["net_rs"] for t in known), 2)}


# ── earlier days, read once ──────────────────────────────────────────────────
def _cache_path(data_dir=None):
    return os.path.join(data_dir or default_data_dir(), "conductor", "scorecards", "read_days.json")


def _code_mark():
    """A mark of this very file: totals worked out by another version of it are never reused."""
    try:
        with open(os.path.abspath(__file__), "rb") as f:
            return zlib.crc32(f.read())
    except OSError:
        return None


def load_cache(data_dir=None):
    """{journal file name: [size, time, totals]}; empty when there is none, it is unreadable or from other code."""
    try:
        with open(_cache_path(data_dir), encoding="utf-8") as f:
            o = json.load(f)
        code = _code_mark()
        if code is not None and isinstance(o, dict) and o.get("code") == code and isinstance(o.get("days"), dict):
            return o["days"]
    except (OSError, ValueError):
        pass
    return {}


def save_cache(cache, data_dir=None):
    """Best effort: without it the next scorecard is only slower."""
    try:
        path = _cache_path(data_dir)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        fsutil.write_text(path, json.dumps({"code": _code_mark(), "days": cache}, ensure_ascii=False), newline="\n")
    except OSError as e:
        print(f"read_days.json not written ({type(e).__name__}): the next scorecard only takes longer")


_SLIM_KEYS = frozenset(("bad_lines", "costs", "day", "end_capital", "estimated", "flat", "has_journal", "lost", "net_rs", "repeated", "rets", "start_capital", "still_open", "trades", "true_fill", "won", "worst", "worst_rs"))         # a cached day without every one of these is read again from its journal


def _slim(card):
    return {k: v for k, v in card.items() if k not in ("trade_list", "refusals")}


def _marks(paper_dir):
    """{file name: [size, time]} from one listing of the folder (asking file by file takes seconds on Windows)."""
    try:
        with os.scandir(paper_dir) as it:
            return {e.name: [e.stat().st_size, e.stat().st_mtime_ns] for e in it if _FILE_RE.match(e.name)}
    except OSError:
        return {}


def _earlier_day(path, day, cache, marks):
    """An earlier day's totals (no trade list), from the cache when the journal has not changed since."""
    name = os.path.basename(path)
    mark = marks.get(name)
    if cache is None or mark is None:
        return _slim(account_day(path, day, full=False))
    hit = cache.get(name)
    if isinstance(hit, list) and len(hit) == 3 and hit[:2] == mark and isinstance(hit[2], dict) and hit[2].get("day") == day \
            and hit[2].keys() >= _SLIM_KEYS:
        return hit[2]
    s = _slim(account_day(path, day, full=False))
    cache[name] = mark + [s]
    return s


# ── the running record ───────────────────────────────────────────────────────
def _record_rows(day_cards, days):
    """day_cards: {account: {day: summary}}; days: the days of this block. One row per account with any of them."""
    base = day_cards.get(BASELINE, {})
    rows = []
    for acct in _order(day_cards):
        mine = [day_cards[acct][d] for d in days if d in day_cards[acct]]
        if not mine:
            continue
        comp = START_CAPITAL
        for s in mine:
            comp *= s["end_capital"] / START_CAPITAL
        row = {
            "account": acct, "days": len(mine),
            "losing_days": sum(1 for s in mine if s["net_rs"] < 0),
            "winning_days": sum(1 for s in mine if s["net_rs"] > 0),
            "flat_days": sum(1 for s in mine if s["net_rs"] == 0),
            "trades": sum(s["trades"] for s in mine), "lost": sum(s["lost"] for s in mine),
            "won": sum(s["won"] for s in mine), "net_rs": round(sum(s["net_rs"] for s in mine), 2),
            "compounded": round(comp, 2), "estimated": sum(s["estimated"] for s in mine),
            "first_day": mine[0]["day"], "last_day": mine[-1]["day"],
            "vs_baseline": None, "cost_rs": None, "cost_trades": None,
        }
        costs = [s["costs"] for s in mine if s["costs"]]
        if costs:
            row["cost_rs"] = round(sum(c["cost_rs"] for c in costs), 2)
            row["cost_trades"] = sum(c["trades"] for c in costs)
        if acct != BASELINE:
            both = [(s["net_rs"], base[s["day"]]["net_rs"]) for s in mine if s["day"] in base]
            if both:
                row["vs_baseline"] = {"days": len(both), "better": sum(1 for a, b in both if a > b),
                                      "worse": sum(1 for a, b in both if a < b),
                                      "same": sum(1 for a, b in both if a == b)}
        rows.append(row)
    return rows


MIN_JUDGE_DAYS, SWING = 10, 13.0      # SWING: spread of one trade's result in %, from the pair's 1,455 rebuilt trades


def enough_to_tell(days):
    """Can the record tell the account's average trade from zero yet? days: one list of results in % per session.
    The range comes from redrawing whole sessions, because trades of one session move together. 23 Dec."""
    import random
    days = [d for d in days if d]
    n = sum(map(len, days))
    if not n:
        return None
    out = {"trades": n, "days": len(days), "mean": round(sum(map(sum, days)) / n, 2), "low": None, "high": None, "call": "too early"}
    if len(days) < MIN_JUDGE_DAYS:
        return out
    r, draws = random.Random(24), []
    for _ in range(2000):
        pick = r.choices(days, k=len(days))
        draws.append(sum(map(sum, pick)) / sum(map(len, pick)))
    draws.sort()
    out["low"], out["high"] = round(draws[49], 2), round(draws[1949], 2)
    out["call"] = "a profit is showing" if out["low"] > 0 else "a loss is showing" if out["high"] < 0 else "cannot tell yet"
    return out


def _tell_lines(t):
    if not t:
        return []
    head = f'**Is the live account proven? {t["call"][0].upper() + t["call"][1:]}.** {t["trades"]} trade{"s" if t["trades"] != 1 else ""} on ' \
           f'{t["days"]} day{"s" if t["days"] != 1 else ""}, average {pct(t["mean"], 2)} a trade after charges'
    head += (f', likely range {pct(t["low"], 2)} to {pct(t["high"], 2)}.' if t["low"] is not None
             else f'. No range before {MIN_JUDGE_DAYS} days with trades.')
    need = lambda x: f"{round((2.8 * SWING / x) ** 2, -1):,.0f}"
    return [head, "", f"One trade swings by about {SWING:.0f} %, so a true average of +3.5 % needs about {need(3.5)} trades to show itself four times in five, "
            f"+2 % after about {need(2)}, +1 % only after about {need(1)}. Looked at every day, luck can fool this line: trust it "
            "only when it has said the same for ten sessions running.", ""]


# ── turned away / skipped ────────────────────────────────────────────────────
_ROW_DAY_RE = re.compile(rb'"day": ?"(\d{4}-\d{2}-\d{2})"')
_TAIL = 4 << 20


def _from_day(f, day):
    """Move the open days.jsonl to a line start at or before the day's first row. learning.record_day keeps the rows
    in day order, so the end of the file is enough for a recent day; anything unexpected reads the whole file."""
    size, back = f.seek(0, os.SEEK_END), _TAIL
    while back < size:
        f.seek(size - back)
        f.readline()                                        # the rest of a line cut in two
        here = f.tell()
        m = _ROW_DAY_RE.search(f.readline()[:200])
        if m and m.group(1).decode() < day:
            f.seek(here)
            return
        back *= 2
    f.seek(0)


def load_book_days(learn_dir, day, books):
    """{book: [trades]} for the day from data/learning/days.jsonl (only the books asked for). The file is large, so
    lines are picked by a byte search before any JSON is parsed. A book with no row is absent from the result."""
    out = {}
    if not books:
        return out
    path = os.path.join(learn_dir, "days.jsonl")
    needle = ('"day": "%s"' % day).encode("ascii")
    needle2 = ('"day":"%s"' % day).encode("ascii")
    try:
        with open(path, "rb") as f:
            _from_day(f, day)
            for raw in f:
                if needle not in raw[:200] and needle2 not in raw[:200]:
                    continue
                try:
                    row = json.loads(raw.decode("utf-8", "replace"))
                except ValueError:
                    continue
                if isinstance(row, dict) and row.get("day") == day and row.get("book") in books:
                    tr = row.get("trades")
                    out.setdefault(row["book"], []).extend(tr if isinstance(tr, list) else [])
    except OSError:
        pass
    return out


def _refusal_rows(refusals, book_days):
    rows = []
    for o in refusals:
        book, key, t = o.get("book"), o.get("key"), o.get("time")
        if o.get("event") == "occupied":
            why = f'already holding {o.get("by") or "another trade"}' + (f' since {o["since"]}' if o.get("since") else "")
            kind = "skipped"
        else:
            why, kind = str(o.get("why") or "no reason recorded"), "turned away"
        row = {"time": t, "book": book, "key": key, "strike": _strike(key), "kind": kind, "why": why,
               "book_trade": None, "book_trade_status": "no record"}
        if book in book_days:
            row["book_trade_status"] = "no matching trade"
            s, best = _secs(t), None
            for tr in book_days[book]:
                if not isinstance(tr, dict) or tr.get("key") != key:
                    continue
                si = _secs(tr.get("time_in"))
                if s is None or si is None or not (s - MATCH_BEFORE_S <= si <= s + MATCH_AFTER_S):
                    continue
                if best is None or abs(si - s) < abs(_secs(best.get("time_in")) - s):
                    best = tr
            if best is not None:
                row["book_trade_status"] = "found"
                row["book_trade"] = {"time_in": best.get("time_in"), "time_out": best.get("time_out"),
                                     "ret_pct": _num(best.get("ret_pct")), "pnl_rs": _num(best.get("pnl_rs")),
                                     "reason": best.get("reason")}
        rows.append(row)
    return rows


# ── the card ─────────────────────────────────────────────────────────────────
def latest_day(journals):
    days = sorted(journals.get(LIVE, {}))
    if not days:
        days = sorted({d for by_day in journals.values() for d in by_day})
    return days[-1] if days else None


def _verdict_part(name, s):
    if not s["has_journal"]:
        return f"{name}: no journal for this day."
    basis = "after charges" if s["true_fill"] else "at rule prices, no charges"
    est = f' ({s["estimated"]} estimated)' if s["estimated"] else ""
    if not s["trades"]:
        return f"{name}: no trades."
    return f'{name}: {s["lost"]} lost, {s["won"]} won, {rupees(s["net_rs"])} {basis}{est}.'


def build(day=None, data_dir=None, cache=None):
    """The scorecard for one day as a dict (nothing is written). day=None takes the latest day with a journal.
    cache: a load_cache() dict, used and filled for the days before DAY."""
    data_dir = data_dir or default_data_dir()
    journals = list_journals(os.path.join(data_dir, "paper"))
    if day is None:
        day = latest_day(journals)
    if day is None:
        raise SystemExit(f"no account journals found under {os.path.join(data_dir, 'paper')}")
    if not _DAY_RE.match(day):
        raise SystemExit(f"DAY must look like 2026-12-24, got {day!r}")

    # every account's every day up to DAY (today in full, earlier days from their exit lines only)
    day_cards, bad_today, bad_earlier = {}, 0, 0
    marks = _marks(os.path.join(data_dir, "paper")) if cache is not None else {}
    for acct, by_day in journals.items():
        for d, path in by_day.items():
            if d > day:
                continue
            s = account_day(path, d) if d == day else _earlier_day(path, d, cache, marks)
            if d == day:
                bad_today += s["bad_lines"]
            else:
                bad_earlier += s["bad_lines"]
            day_cards.setdefault(acct, {})[d] = s
    for acct in day_cards:
        day_cards[acct] = dict(sorted(day_cards[acct].items()))

    # 1. today, side by side
    today = []
    for acct in _order(set(day_cards) | set(PRIMARY)):
        s = day_cards.get(acct, {}).get(day)
        if s is None:
            if acct in PRIMARY and day >= SINCE.get(acct, ""):
                s = account_day(None, day)
            else:
                continue
        elif acct not in PRIMARY and not s["trades"]:
            continue
        row = {k: v for k, v in s.items() if k != "refusals"}
        row["account"] = acct
        for t in row["trade_list"]:
            t.pop("_paths", None)
        today.append(row)
    live = next(r for r in today if r["account"] == LIVE)
    base = next(r for r in today if r["account"] == BASELINE)

    # 2. the running record
    all_days = sorted({d for by_day in day_cards.values() for d in by_day})
    rec_days = [d for d in all_days if d >= RECORD_FROM]
    pre_days = [d for d in all_days if TRUE_FILL_FROM <= d < RECORD_FROM]
    rule_days = [d for d in all_days if d < TRUE_FILL_FROM]
    slim = {a: {d: _slim(s) for d, s in by.items()} for a, by in day_cards.items()}
    record = {
        "since": RECORD_FROM, "days": rec_days, "rows": _record_rows(slim, rec_days),
        "true_fill_before_record": {"days": pre_days, "rows": _record_rows(slim, pre_days)},
        "rule_prices": {"days": rule_days, "rows": _record_rows(slim, rule_days)},
        "enough_to_tell": enough_to_tell([slim[LIVE][d]["rets"] for d in rec_days if d in slim.get(LIVE, {})]),
        "live_by_day": [{"day": d, "trades": s["trades"], "lost": s["lost"], "won": s["won"], "net_rs": s["net_rs"],
                         "end_capital": s["end_capital"], "basis": "after charges" if s["true_fill"] else "rule prices"}
                        for d, s in slim.get(LIVE, {}).items()],
    }

    # 3. turned away / skipped by the live account
    live_ref = day_cards.get(LIVE, {}).get(day, {}).get("refusals", [])
    book_days = load_book_days(os.path.join(data_dir, "learning"), day, {o.get("book") for o in live_ref})
    refusals = _refusal_rows(live_ref, book_days)

    # 4. Only a reconciled after-close review can certify a full comparison.
    # The plain count from the accounts' own journals is always available: a fault in the review,
    # or a night on which it has not run yet, must never cost the scorecard its round section.
    review = None
    if day >= rounds.ROUNDS[0]["from"]:
        try:
            from .evolution import saved_round
            review = saved_round(data_dir, day)
        except Exception:
            review = None
    if not review:
        spec, dates = rounds.shown(day), []
        try:
            if day >= rounds.ROUNDS[0]["from"]:
                from .evolution_round import window
                spec, dates = window(day)
        except Exception:
            pass
        review = rounds.standing(spec, slim, day)
        if day >= rounds.ROUNDS[0]["from"]:
            # An unreconciled journal tally is never a formal result, even on session 20.
            review.update(review_pending=True, over=False, passed=[], leader=None, leader_ahead_rs=None)
            if dates:
                review["done"] = len(dates)
            for row in review["rows"]:
                row["passed"] = False
    # 5. the verdict
    verdict = _verdict_part("Live account", live) + " " + _verdict_part("The live rules of 23 December on the same day", base)

    return {
        "day": day, "verdict": verdict, "true_fill": day >= TRUE_FILL_FROM,
        "basis": "order-book prices less charges" if day >= TRUE_FILL_FROM else "rule prices, no charges",
        "today": today, "record": record, "refusals": refusals,
        "round": review,
        "book_record_available": bool(book_days),
        "bad_lines": {"today": bad_today, "earlier_days": bad_earlier},
        "notes": {"start_capital": START_CAPITAL, "true_fill_from": TRUE_FILL_FROM, "record_from": RECORD_FROM,
                  "best_point": "rule prices, from path lines, the exit line's best_prem or its reason"},
    }


# ── the text ─────────────────────────────────────────────────────────────────
def _trade_line(t, true_fill):
    basis = "after charges" if true_fill else "rule prices, no charges"
    est = ", estimated from the capital column" if t["estimated"] else ""
    head = (f'- {t["time_in"] or "?"} to {t["time_out"] or "?"}  {t["book"]}  {t["strike"]}: '
            f'{rupees(t["net_rs"], 2)} {basis}{est}; rule {pct(t["ret_pct"], 2)}; out on: {t["reason"] or "?"}.')
    if t["best_pct"] is None:
        return head + " Best point: not recorded."
    back = f'gave back {abs(t["given_back_pct"]):.2f} points of premium %'
    if t["given_back_rs"] is not None:
        back += f' ({rupees(t["given_back_rs"], 0, sign=False)} rule)'
    at = f' at {t["best_time"]}' if t["best_time"] else ""
    return head + f' Best point {pct(t["best_pct"], 2)}{at} (rule); {back}.'


def _record_table(rows, with_vs):
    out = ["| Account | Days | Losing days | Winning days | Trades | Lost | Won | Sum of days | 1 lakh compounded |"
           + (" Against the live rules of 23 December |" if with_vs else ""),
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|" + ("---|" if with_vs else "")]
    for r in rows:
        line = (f'| {label(r["account"])} | {r["days"]} | {r["losing_days"]} | {r["winning_days"]} | {r["trades"]} '
                f'| {r["lost"]} | {r["won"]} | {rupees(r["net_rs"])} | {rupees(r["compounded"], sign=False)} |')
        if with_vs:
            v = r["vs_baseline"]
            if r["account"] == BASELINE:
                line += " (itself) |"
            elif v is None:
                line += " no shared days |"
            else:
                line += f' better on {v["better"]} days, worse on {v["worse"]}' + \
                        (f', same on {v["same"]}' if v["same"] else "") + " |"
        out.append(line)
    return out


def _cost_table(card):
    """What charges and order-book fills cost each of the main accounts against rule prices, today and in the record."""
    since = {r["account"]: r for r in card["record"]["rows"]}
    L = ["**What charges and order-book fills cost, against rule prices**", "",
         "| Account | Trades | At rule prices | Order-book fills | Charges | After charges | Fills and charges together "
         f"| Together since {card['record']['since']} | Note |", "|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    for r in card["today"]:
        c = r["costs"]
        if r["account"] not in PRIMARY or not r["has_journal"] or not c:
            continue
        notes = []
        if c["trades"] > c["split"]:
            k = c["trades"] - c["split"]
            notes.append(f'{k} trade{"s" if k != 1 else ""} ({rupees(c["unsplit_rs"])}) not split into fills and charges')
        if c["unknown"]:
            notes.append(f'{c["unknown"]} trade{"s" if c["unknown"] != 1 else ""} without a rule result left out')
        tot = since.get(r["account"])
        ran = "-" if not tot or tot["cost_rs"] is None else f'{rupees(tot["cost_rs"])} on {tot["cost_trades"]} trade{"s" if tot["cost_trades"] != 1 else ""}'
        L.append(f'| {label(r["account"])} | {c["trades"]} | {rupees(c["rule_rs"])} | {rupees(c["fills_rs"])} '
                 f'| {rupees(c["charges_rs"])} | {rupees(c["after_rs"])} | {rupees(c["cost_rs"])} | {ran} | {"; ".join(notes)} |')
    return L + ["", "Minus = it cost the account money; plus = the account got a better price than the rule's.", ""]


def _round_lines(r):
    """The improvement loop (apex/conductor/rounds.py): the frozen live account against its challengers, counted only."""
    if not r:
        return []
    name = lambda a: book_names.name(a) if a != LIVE else "Live account"
    L = [f'## The round: {r["name"]}, session {r["done"]} of {r["sessions"]} (from {r["from"]})', ""]
    if r.get("recovery_pending"):
        return L + ["Today's review is saved. Earlier sessions still need reconciliation. "
                    "The round decision is withheld until recovery completes.", ""]
    if r.get("review_pending"):
        return L + ["Reconciliation pending or unavailable. No candidate can be named from the plain ledger.", ""]
    if not r["done"]:
        return L + ["Not begun yet. The live account stays as it is for the whole round; the challengers below are only counted.",
                    "", "Challengers: " + "; ".join(name(x["account"]) for x in r["rows"]) + ".", ""]
    if not r["over"]:
        left = r["sessions"] - r["done"]
        if "eligible_days" in r:
            L.append(f'{r["eligible_days"]} of {r["done"]} scheduled live sessions eligible. '
                     f'{r["clean_days_needed"]} matched days needed by the end.')
            L.extend(f"- {reason}" for reason in r["issues"])
            L.extend(f"- {name(x['account'])} · {reason}" for x in r["rows"] for reason in x["issues"])
        L.append(f"{left} sessions left. Read the comparisons once, after the last session.")
        if left <= rounds.WARN_LAST and not r.get("next_registered"):
            L.append("**The next round is not registered yet.** The same policies will repeat by default.")
        return L + [""]
    if r.get("eligible_days") == 0:
        return L + ["No eligible live days. No result can be reported.", *r.get("issues", []), ""]
    L += [f'Live account over the round: {rupees(r["live_net_rs"])} after charges, {r["live_trades"]} trades, '
          f'{r["live_losing_days"]} losing day{"s" if r["live_losing_days"] != 1 else ""}, '
          f'{r["live_runners"]} trade{"s" if r["live_runners"] != 1 else ""} of +{rounds.RUNNER_PCT:.0f} % or more.', ""]
    if r.get("rules_changed"):
        L += ["**The settings of the round's accounts changed on " + ", ".join(r["rules_changed"]) +
              ".** The days before and after are not one test; say so when the round is read.", ""]
    if "eligible_days" in r:
        L += [f'{r["eligible_days"]} of {r["done"]} scheduled live sessions eligible. Challenger comparisons use matched days only.',
              f'At least {r["clean_days_needed"]} clean matched sessions are required. '
              "Missing, incomplete or incompatible dates are excluded.", ""]
        L.extend(f"- {reason}" for reason in r.get("issues", []))
        L.extend(f"- Owner recorded a policy change · {reason}" for reason in r.get("rebaselined", []))
        L += ["", "| Account | Full depth on both sides | Best-quote legs | Largest booked fall | Missed live runners |",
              "|---|---:|---:|---:|---:|"]
        for x in [dict(r["live_risk"], account=LIVE, trades=r["live_trades"]), *r["rows"]]:
            L.append(f'| {name(x["account"])} | {x["depth_trades"]}/{x["trades"]} | {x["touch_legs"]} | '
                     f'{rupees(x["drawdown_rs"], 2, sign=False)} | {x["lost_runners"]} |')
        L += ["", "Booked drawdown uses after-charge closes. It cannot measure an intervening unrealized low.",
              "Six screens select candidates only. A concern blocks two-round confirmation. With any estimated fills, "
              f'confirmation needs at least {rounds.MIN_DIFFERENT} differing days without estimates and a lead '
              "averaging at least ₹10 per differing day on that subset. The adjusted 5% gate assumes independent "
              "days and symmetric differences. It can miss rare runners or mislead when losses cluster. "
              "Power for the actual books is unknown. The adjustment covers one round only.",
              "The worst-loss tolerance is 10% of the matched live daily median absolute deviation, "
              "bounded at ₹10 and ₹1,000. This is a materiality convention.",
              "Estimated-leg price sensitivities charge both accounts. Only the 25 bp case gates confirmation. "
              "The other rates illustrate sensitivity, without predicting executable cost.", ""]
        for x in r["rows"]:
            if not x["tests"]["days"]:
                L.append(f'- {name(x["account"])} · too few differing days to decide between the accounts.')
            L.extend(f'- {name(x["account"])} · {reason}' for reason in x["issues"])
            L.extend(f'- {name(x["account"])} · {reason}' for reason in x.get("guard_notes", []))
            if x.get("execution_unverified"):
                L.append(f'- {name(x["account"])} · whole-position execution unverified on one or both accounts.')
            if x.get("stress_table"):
                L.append(f'- {name(x["account"])} · price sensitivities · ' + " · ".join(
                    f'{p["bps"]} bp → {rupees(p["ahead_rs"],2)}' for p in x["stress_table"]))
            if x.get("adjusted_pct") is not None:
                L.append(f'- {name(x["account"])} · paired sign-flip confirmation gate across all challengers '
                         f'{x["adjusted_pct"]:.6g}%. Assumes independent days and symmetric differences.')
        L.append("")
    L += ["| Challenger | Days | Better than live | Worse | Same | Losing days | Trades | Trades of +20 % or more | Ahead of live | Ahead without its best day | Tests passed |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for x in r["rows"]:
        gone = f' ({x["missing_days"]} missing or ineligible)' if x["missing_days"] else ""
        L.append(f'| {name(x["account"])}{gone} | {x["days"]} | {x["better"]} | {x["worse"]} | {x["same"]} | {x["losing_days"]} '
                 f'| {x["trades"]} | {x["runners"]} | {rupees(x["ahead_rs"])} | {rupees(x["ahead_without_best_rs"])} '
                 f'| {sum(x["tests"].values())} of {len(x["tests"])} |')
    L.append("")
    L.append(f"A challenger passes only with all {len(rounds.TESTS)}: " + "; ".join(t for _, t in rounds.TESTS) + ".")
    est = [(name(x["account"]), x["estimated"]) for x in r["rows"] if x["estimated"]]
    if r["live_estimated"] or est:
        L.append(("Trades with a best-quote estimate on at least one leg · " if "eligible_days" in r
                  else "Trades whose result was estimated, not read from fills: ") +
                 "; ".join([f'Live account {r["live_estimated"]}'] * bool(r["live_estimated"]) + [f"{a} {n}" for a, n in est]) + ".")
    L.append("**The round is over.** " + ("Candidates passing all six screens · " + ", ".join(name(a) for a in r["passed"]) +
                                           ". Check concerns and seek independent confirmation. Any change is the owner's decision."
                                           if r["passed"] else "No challenger qualified for review. The live account stays."))
    if r.get("confirmed"):
        L.append("Repeated in the next comparison · " + ", ".join(name(a) for a in r["confirmed"]))
    if r.get("next"):
        L += ["", "Waiting for the next round: " + "; ".join(f"{what} ({who}, {d})" for d, who, what in r["next"]) + "."]
    if "eligible_days" in r:
        L += ["", "A fresh comparison begins at the next round boundary. The same registered policies continue unless a successor has been specified in advance. No automatic promotion."]
    return L + [""]


def render(card):
    day, tf = card["day"], card["true_fill"]
    L = [f"# Scorecard {day}", "", card["verdict"], ""]
    if card.get("interim"):
        L[2] = "Interim ledger at an early stop. No final session result."
    L += [f"Figures for this day: {card['basis']}. Every account starts each day with {rupees(START_CAPITAL, sign=False)}, all in.", ""]

    L += ["## 1. Today, account by account", ""]
    res = "Result after charges" if tf else "Result (rule prices, no charges)"
    L += [f"| Account | Trades | Lost | Won | {res} | Ending capital | Worst trade | Note |",
          "|---|---:|---:|---:|---:|---:|---|---|"]
    for r in card["today"]:
        if not r["has_journal"]:
            L.append(f'| {label(r["account"])} | - | - | - | - | - | - | no journal for this day |')
            continue
        notes = []
        if r["estimated"]:
            notes.append(f'estimated ({r["estimated"]} trade{"s" if r["estimated"] != 1 else ""} from the capital column)')
        if r.get("repeated"):
            notes.append(f'{r["repeated"]} sale written twice after a restart, counted once')
        if r["still_open"]:
            notes.append(f'{r["still_open"]} entry without an exit line')
        if abs(r["end_capital"] - r["start_capital"] - r["net_rs"]) > 1.0:
            notes.append("ending capital does not match the trades: "
                         f'{rupees(r["end_capital"] - r["start_capital"] - r["net_rs"])} unexplained')
        if r["bad_lines"]:
            notes.append(f'{r["bad_lines"]} unreadable line{"s" if r["bad_lines"] != 1 else ""} skipped')
        worst = f'{rupees(r["worst_rs"], 2)} ({r["worst"]})' if r["worst"] else "-"
        L.append(f'| {label(r["account"])} | {r["trades"]} | {r["lost"]} | {r["won"]} | {rupees(r["net_rs"], 2)} '
                 f'| {rupees(r["end_capital"], 2, sign=False)} | {worst} | {"; ".join(notes)} |')
    L.append("")
    if tf:
        L += _cost_table(card)
    for r in card["today"]:
        if r["account"] in PRIMARY and r["trade_list"]:
            L += [f'**{label(r["account"])}, each trade**', ""]
            L += [_trade_line(t, tf) for t in r["trade_list"]]
            L.append("")
    L += ["Each trade of the other accounts is in the .json file beside this one.", ""]

    L += _round_lines(card.get("round"))
    rec = card["record"]
    L += [f"## 2. Running record since {rec['since']} (after charges)", ""]
    L += ["Read this beside it: on the 471 sessions before the two books were picked (Nov 2024 to Oct 2026, rebuilt from real "
          "one-minute option prices) the pair lost on 262 days and 867 of 1,455 trades, -0.12 % a trade after costs. "
          "A few good weeks do not outweigh that; it takes months of this table.", ""]
    if rec["rows"]:
        L += [f"{len(rec['days'])} day{'s' if len(rec['days']) != 1 else ''}: {rec['days'][0]} to {rec['days'][-1]}.", ""]
        L += _tell_lines(rec["enough_to_tell"])
        L += _record_table(rec["rows"], True)
    else:
        L.append("No days yet.")
    L.append("")
    pre = rec["true_fill_before_record"]
    if pre["rows"]:
        L += [f"**Before the record starts, after charges ({', '.join(pre['days'])}; not added to the record)**", ""]
        L += _record_table([r for r in pre["rows"] if r["account"] in PRIMARY], False)
        L.append("")
    old = rec["rule_prices"]
    if old["rows"]:
        L += [f"**Earlier days: rule prices, no charges ({len(old['days'])} days, {old['days'][0]} to {old['days'][-1]}; "
              f"not comparable, not added to the record)**", ""]
        L += _record_table([r for r in old["rows"] if r["account"] in PRIMARY], False)
        L.append("")

    L += ["## 3. Signals the live account turned away or skipped today", ""]
    if not card["refusals"]:
        L.append("None.")
    else:
        if not card["book_record_available"]:
            L += ["The books' own trades for this day are not on file yet (they are written at the engine's close).", ""]
        L += ["| Time | Book | Contract | What | Reason | The book's own trade (rule prices) |", "|---|---|---|---|---|---|"]
        for r in card["refusals"]:
            b = r["book_trade"]
            if b:
                own = f'{b["time_in"]} to {b["time_out"]}: {pct(b["ret_pct"], 2)}; out on: {b["reason"] or "?"}'
            elif r["book_trade_status"] == "no matching trade":
                own = "the book has no trade of its own for this signal"
            else:
                own = "not on file"
            L.append(f'| {r["time"]} | {r["book"]} | {r["strike"]} | {r["kind"]} | {r["why"].replace("|", "/")} | {own.replace("|", "/")} |')
    L.append("")
    bad = card["bad_lines"]
    if bad["today"] or bad["earlier_days"]:
        L += [f"Unreadable journal lines skipped: {bad['today']} today, {bad['earlier_days']} on earlier days.", ""]
    return "\n".join(L)


def save(card, text, data_dir=None):
    """Writes scorecard_<DAY>.md and .json under <data>/conductor/scorecards (atomic swap). Returns the two paths."""
    out_dir = os.path.join(data_dir or default_data_dir(), "conductor", "scorecards")
    os.makedirs(out_dir, exist_ok=True)
    md = os.path.join(out_dir, f"scorecard_{card['day']}.md")
    js = os.path.join(out_dir, f"scorecard_{card['day']}.json")
    fsutil.write_text(md, text + "\n", newline="\n")
    fsutil.write_text(js, json.dumps(card, ensure_ascii=False, indent=1) + "\n", newline="\n")
    return md, js


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    day, data_dir, do_save, after_close, interim = None, None, True, False, False
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--data" and i + 1 < len(argv):
            data_dir = argv[i + 1]
            i += 1
        elif a == "--no-save":
            do_save = False
        elif a == "--after-close":
            after_close = True
        elif a == "--interim":
            interim = True
        elif a in ("-h", "--help"):
            print(__doc__)
            return 0
        else:
            day = a
        i += 1
    if interim and (not day or not data_dir or after_close or not do_save):
        raise SystemExit("--interim requires a dated plain ledger with an explicit data folder")
    if after_close:
        if not day or not do_save:
            raise SystemExit("--after-close requires an explicit completed DAY and saving enabled")
        from apex import config
        from datetime import date
        now = config.now_ist()
        today = now.date().isoformat()
        if not config.is_trading_day(date.fromisoformat(day)):
            raise SystemExit("No scheduled session on this date")
        if (day > today or (day == today and (now.hour, now.minute) < config.MARKET_CLOSE)
                or (config.is_trading_day(now.date()) and config.MARKET_OPEN <= (now.hour, now.minute) < config.MARKET_CLOSE)):
            raise SystemExit("Progress review only runs outside the session on a closed day")
    cache = load_cache(data_dir)
    before = dict(cache)
    card = build(day, data_dir, cache)
    if interim:
        card.update(interim=True, live_reconciled=False)

    def finish(announce=True):
        rnd = rounds.shown(card["day"])
        if (do_save and not interim and rnd and card.get("round") and not card["round"].get("review_pending")
                and "eligible_days" not in card["round"]):
            rec = rounds.stamp(data_dir or default_data_dir(), rnd, card["day"])
            card["round"]["rules_changed"] = [c["day"] for c in (rec or {}).get("changes", [])]
        text = render(card)
        if announce:
            print(text)
        if do_save:
            md, js = save(card, text, data_dir)
            if cache != before:
                save_cache(cache, data_dir)
            if announce:
                print(f"Saved: {md}\n       {js}")

    # The ordinary scorecard is written FIRST. The Progress review is the slower, newer step; if it fails,
    # is killed or runs out of time, the day's scorecard and the record strip are already safe.
    # A manual rerun must not downgrade a completed scorecard before a conflicting
    # settings record has been checked. Only replace that report on a successful review.
    protected = False
    if do_save and card["day"] >= rounds.ROUNDS[0]["from"]:
        try:
            path = os.path.join(data_dir or default_data_dir(), "conductor", "scorecards",
                                f'scorecard_{card["day"]}.json')
            with open(path, encoding="utf-8") as f:
                previous = json.load(f)
            protected = (previous.get("day") == card["day"] and "eligible_days" in (previous.get("round") or {}))
        except (OSError, ValueError, TypeError, AttributeError):
            pass
    if protected:
        print(f'Existing reviewed scorecard retained for {card["day"]} pending reconciliation.')
    else:
        finish()
    if after_close:
        base = data_dir or default_data_dir()
        try:
            from .evolution import publish, missed_days
            # Snapshot the recovery list before the current review closes an old window.
            # Even a stalled earlier journal must not consume today's publication budget.
            try:
                missing = missed_days(base, card["day"])
            except Exception as exc:
                print(f"Progress review backlog unavailable ({type(exc).__name__}: {exc})")
                missing = []

            def publish_today(defer_close=False):
                # Settle yesterday's evidence before deciding the prior window.
                opts = {"defer_close": True} if defer_close else {}
                card["round"], dashboard = publish(base, card, **opts)
                if defer_close:
                    card["round"] = dict(card["round"], recovery_pending=True, review_pending=True,
                                         over=False, passed=[], confirmed=[], rows=[], leader=None, leader_ahead_rs=None)
                card["live_reconciled"] = dashboard["live"]["valid"]
                finish(announce=False)
                print(f'Progress review published for {day} · {len(dashboard["issues"])} evidence notices', flush=True)

            try:
                publish_today(defer_close=bool(missing))
            except Exception as exc:
                print(f"Progress review failed for {day} ({type(exc).__name__}: {exc}). The plain ledger is retained.", flush=True)
            for earlier in missing:
                try:
                    old = build(earlier, data_dir, cache)
                    old["round"], dashboard = publish(base, old, late=True)
                    old["live_reconciled"] = dashboard["live"]["valid"]
                    save(old, render(old), data_dir)
                    print(f"Progress review filled in for {earlier}", flush=True)
                except Exception as exc:
                    print(f"Progress review for {earlier} not filled in ({type(exc).__name__}: {exc})")
            if missing:
                # Re-read the matched dates now that new comparison days are available.
                # A crash here still leaves today's first report in place.
                publish_today()
        except Exception as exc:
            print(f"Progress review failed ({type(exc).__name__}: {exc}). The scorecard above is saved; "
                  f"run the review again with: py -3.13 -m apex.conductor.scorecard {day} --after-close")
    return 0


if __name__ == "__main__":
    sys.exit(main())
