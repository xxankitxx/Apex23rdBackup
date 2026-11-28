"""
Frozen entry rules as code (Conductor stage 5, the restricted books; docs/31, apex/rules/register.json).

A book whose parameters carry `rules=("R-00x", ...)` is a RESTRICTED book: the same book with those conditions
switched on. At an entry (after the contract is chosen, at the trigger second) each listed rule that applies to the
entry's pattern is checked on the weather photograph (apex/engine/weather.py, which reads only data that had
arrived by then). A failed check skips the setup, like every other entry veto; nothing else about the book changes.

The code below is the register's text, nothing more: R-002 and R-003 read the same er60 / dir60 / breadth_dir values
the photograph records, with the register's numbers. tests/test_restricted_books.py checks every coded rule
against the register (id present, frozen, condition numbers) so the two cannot drift apart.
"""
from datetime import date
import json
import math
import os

TREND_PATTERNS = ("SPOT-BREAKOUT", "SPOT-RETEST", "SPOT-RETEST-FILL", "SPOT-PULLBACK", "ORB", "CO-FIRST", "FORMING",
                  "BASKET-LED", "FUTURES-LED", "FOLLOW", "COUNCIL-NORM")
IMPULSE_PATTERNS = ("SPOT-BREAKOUT", "ORB", "SPOT-PULLBACK", "CO-FIRST", "FORMING", "BASKET-LED", "FUTURES-LED")
LONG_HOLD_PATTERNS = ("ORB",)                    # R-005: median hold > 15 min on the live record 19 Oct - 6 Nov

ER60_MIN = 0.35                                  # R-002
BREADTH_MIN = 0.60                               # R-003
COUNCIL_NORM_END = (12, 0)                       # R-004
LONG_HOLD_END = (14, 30)                         # R-005


def entry_pattern(book, ctx, why=None):
    """The entry's pattern, as the diaries classify it (apex/conductor/diary.py)."""
    w = str(why or "")
    if w.startswith("COUNCIL EXP"):
        return "COUNCIL-EXP"
    if w.startswith("COUNCIL NORM"):
        return "COUNCIL-NORM"
    if getattr(book, "name", "") == "t28_fwd":
        return "FWD-PULLBACK"
    return book.ctl.get("ep_type") or (ctx.get("episode") or {}).get("type") or "UNKNOWN"


def _hm(ctx):
    t = ctx.get("now_dt")
    return (t.hour, t.minute) if t is not None else None


def r002(w, ctx, pattern):
    if pattern not in TREND_PATTERNS or w.get("expiry_day") is not False:
        return None                                  # normal days only (an unknown day type is not a normal day)
    er, d = w.get("er60"), w.get("dir60")
    if w.get("mins_open") is not None and w["mins_open"] < 60:
        return "R-002: before 10:15 (no full last hour yet)"
    if er is None or d is None:
        return "R-002: last hour's trend unknown (before 10:15 or a data hole)"
    if er < ER60_MIN or d != 1:
        return f"R-002: last hour not trending our way (efficiency {er:.2f}, direction {'with' if d == 1 else 'against'})"
    return None


def r003(w, ctx, pattern):
    if pattern not in IMPULSE_PATTERNS:
        return None
    b = w.get("breadth_dir")
    if b is None:
        return "R-003: breadth unknown"
    if b < BREADTH_MIN:
        return f"R-003: breadth {b:.0%} < {BREADTH_MIN:.0%}"
    return None


def r004(w, ctx, pattern):
    if pattern != "COUNCIL-NORM" or w.get("expiry_day") is not False:
        return None
    hm = _hm(ctx)
    if hm is not None and hm >= COUNCIL_NORM_END:
        return "R-004: council normal-day entries end 12:00"
    return None


def r005(w, ctx, pattern):
    if pattern not in LONG_HOLD_PATTERNS:
        return None
    hm = _hm(ctx)
    if hm is not None and hm >= LONG_HOLD_END:
        return "R-005: long-hold family, no entry from 14:30"
    return None


def r032(w, ctx, pattern):
    """Opposite-Expansion Veto (DOC 85/86 / DOC 92 §5.3):
    On normal sessions (>= 1 DTE), veto entries when market is in active counter-trend expansion
    (breadth_dir < 0.35 and fmv300 < -15.0).
    On 0-DTE expiry sessions, this normal-day guard does NOT apply."""
    day = ctx.get("day") if ctx else None
    exp = ctx.get("expiry") if ctx else (w.get("expiry") if w else None)
    if day and exp and day == exp:
        return None  # Expiry session: R-032 is a normal-day guard only
    b_dir = float(w.get("breadth_dir") or 0.5) if w else 0.5
    fmv = float(w.get("fmv300") or 0.0) if w else 0.0
    if b_dir < 0.35 and fmv < -15.0:
        return f"R-032: counter-expansion trap veto (breadth_dir={b_dir:.2f} < 0.35 and fmv300={fmv:.1f} < -15.0)"
    return None


CODED = {"R-002": r002, "R-003": r003, "R-004": r004, "R-005": r005, "R-032": r032}

# 8 Nov (Conductor): a rule the register states as factor / op / line (register.propose, the weather cards) is checked
# here straight from the photograph: `weather_trig.<factor> <op> <line>`; a missing value blocks the entry, like
# R-002's unknown trend. An indicator factor "field=value" (search.features) is 1.0 when str(field) == value.
REGISTER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "rules", "register.json")
_REG = {"path": None, "mtime": None, "rules": {}, "error": None}


def register_rules(path=REGISTER):
    """{id: rule} from the register (re-read when the file changes; the register is add-only)."""
    try:
        mt = os.path.getmtime(path)
    except OSError as e:
        if _REG["path"] != path:
            return {}
        _REG["error"] = f"{type(e).__name__}: {e}"         # the file vanished mid-session: the last good copy stays
        return _REG["rules"]
    if _REG["path"] == path and _REG["mtime"] == mt:
        _REG["error"] = None                               # the file is there and is the one in force: no trouble now
    if _REG["path"] != path or _REG["mtime"] != mt:
        try:
            with open(path, encoding="utf-8") as fh:
                new = {r["id"]: r for r in json.load(fh)["rules"]}
        except (OSError, ValueError, KeyError, TypeError) as e:
            # 16 Nov (review): a half-saved, locked or broken register must never raise into the account's step (every
            # account would lose the trigger, the rule-free leader included). The last good copy stays in force. The
            # failed read is NOT remembered under the file's time, so the next call tries again: a half-saved file is
            # usually whole a moment later. The error is kept for the account's log and for config.validate().
            _REG["error"] = f"{type(e).__name__}: {e}"
            if _REG["path"] != path:
                _REG["rules"], _REG["path"], _REG["mtime"] = {}, path, None
            return _REG["rules"]
        _REG["rules"], _REG["error"] = new, None
        _REG["path"], _REG["mtime"] = path, mt
    return _REG["rules"]


def register_error():
    """Why the register could not be read the last time it changed (None when it was read)."""
    register_rules()
    return _REG.get("error")


def checkable(rule):
    """True when a machine can run the rule: a factor line, or a non-empty allow_all / block_any. A prose-only row
    answers "not a factor rule" to every trigger, so it must never stand on a pool row or as a guard."""
    if rule.get("allow_all") or rule.get("block_any"):
        return True
    return rule.get("factor") is not None and rule.get("op") in (">=", "<") and rule.get("line") is not None


def factor_value(w, factor):
    """The photo's value for a card factor: a field, or an indicator 'field=value' (1.0 / 0.0); None if unknown."""
    if "=" in factor:
        k, c = factor.split("=", 1)
        v = (w or {}).get(k)
        return None if v is None else (1.0 if str(v) == c else 0.0)
    v = (w or {}).get(factor)
    if v is None or isinstance(v, bool):
        return None if v is None else (1.0 if v else 0.0)
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def derived(w):
    """16 Nov (owner: "without using option greeks or mathematics before entering"; docs/65). Measurements worked out
    FROM the photograph, in the option's own units, so a register rule can check them like any other item:
        need10_pts    index points the option needs for +10 % of premium: 0.10 * premium / |delta|
        room_ext_pts  points from the index to the day's extreme AHEAD of the trade (the high for a call, the low for a put)
        room_ext_x    that room in units of need10_pts (0.5 = the day's extreme is half the needed move away)
        room_lvl_x    the nearer of the day's extreme and the next floor pivot ahead, in units of need10_pts
    Only what can be worked out is returned. The engine and the offline simulator both add these before a rule runs."""
    out = {}
    if not w:
        return out
    try:
        d, prem = float(w["delta"]), float(w["premium"])
    except (KeyError, TypeError, ValueError):
        return out
    if abs(d) < 1e-6 or prem <= 0:
        return out
    need = 0.10 * prem / abs(d)
    out["need10_pts"] = round(need, 3)
    ext = w.get("dist_hi") if d > 0 else w.get("dist_lo")
    try:
        ext = float(ext)
    except (TypeError, ValueError):
        return out
    out["room_ext_pts"] = round(ext, 2)
    out["room_ext_x"] = round(ext / need, 4)
    try:
        piv = float(w.get("piv_next_ahead"))
        out["room_lvl_x"] = round(min(ext, piv) / need, 4)
    except (TypeError, ValueError):
        out["room_lvl_x"] = out["room_ext_x"]
    return out


def _cond(c, w):
    """One {factor, op, line} check on a photograph: (True | False | None when the item is unknown, value)."""
    v = factor_value(w, c.get("factor"))
    if v is None:
        return None, None
    try:
        line = float(c.get("line"))
    except (TypeError, ValueError):
        return None, v
    op = c.get("op")
    return (v >= line if op == ">=" else (v < line if op == "<" else None)), v


def _say(c, v=None):
    return f"{c.get('factor')}" + (f" = {v:g}" if v is not None else "") + f" {c.get('op')} {float(c.get('line')):g}"


def composite(rule, w):
    """16 Nov (owner: the live account must check the photograph before it buys; docs/65). A register rule made of
    several yes/no checks, each on ONE photograph item:
        allow_all  [check, ...]            enter only if EVERY check holds; an unknown item refuses (as R-019 does)
        block_any  [[check, ...], ...]     refuse if in ANY group EVERY check holds; an unknown item never blocks
    A veto must not turn a missing measurement into a missed trade, so block_any needs every item of the group known.
    None = allowed, else the refusal text."""
    rid = rule.get("id")
    fam = str(rule.get("family") or "")
    if "normal_day" in fam and (w.get("dte") == 0 or w.get("expiry_day") is True):
        return None
    if "expiry_day" in fam and (w.get("dte") is not None and w.get("dte") > 0):
        return None
    for c in rule.get("allow_all") or ():
        ok, v = _cond(c, w)
        if ok is None:
            return f"{rid}: {c.get('factor')} unknown at the trigger"
        if not ok:
            return f"{rid}: needs {_say(c)}, it is {v:g}"
    for i, grp in enumerate(rule.get("block_any") or ()):
        res = [_cond(c, w) for c in grp]
        if res and all(ok is True for ok, _v in res):
            return f"{rid}: veto {i + 1} (" + " and ".join(_say(c, v) for c, (_ok, v) in zip(grp, res)) + ")"
    return None


def rule_problems(rule):
    """Why a register rule cannot be checked as written (empty list = fine). Coded rules and prose-only rows pass."""
    bad, rid = [], rule.get("id")

    def chk(c, where):
        if not isinstance(c, dict) or not isinstance(c.get("factor"), str) or c.get("op") not in (">=", "<"):
            bad.append(f"{rid}: {where}: each check needs a factor and an op of >= or <")
            return
        try:
            float(c.get("line"))
        except (TypeError, ValueError):
            bad.append(f"{rid}: {where}: line {c.get('line')!r} is not a number")
    for c in rule.get("allow_all") or ():
        chk(c, "allow_all")
    for i, grp in enumerate(rule.get("block_any") or ()):
        if not isinstance(grp, (list, tuple)) or not grp:
            bad.append(f"{rid}: block_any group {i + 1} is empty")
            continue
        for c in grp:
            chk(c, f"block_any group {i + 1}")
    return bad


def generic(rule, w):
    """A factor/op/line rule on a photograph: None = allowed, else the refusal text."""
    if rule.get("allow_all") is not None or rule.get("block_any") is not None:
        return composite(rule, w)
    f, op, line = rule.get("factor"), rule.get("op"), rule.get("line")
    if f is None or op not in (">=", "<") or line is None:
        return f"{rule.get('id')}: not a factor rule"
    v = factor_value(w, f)
    if v is None:
        return f"{rule['id']}: {f} unknown at the trigger"
    ok = v >= float(line) if op == ">=" else v < float(line)
    return None if ok else f"{rule['id']}: {f} = {v:g}, needs {op} {float(line):g}"


def check_rule(rid, w, ctx, pattern, reg=None):
    """One rule id on one photograph: None = allowed, else the refusal text. Coded rules first, then the register."""
    fn = CODED.get(rid)
    if fn is not None:
        return fn(w, ctx, pattern)
    r = (reg if reg is not None else register_rules()).get(rid)
    if r is None:
        return f"{rid}: not in the register"           # never trade on a rule that cannot be checked
    from .feature_quality import problems
    quality = problems(r)
    if quality:
        return quality[0]
    return generic(r, w)


_OPEN_MINS_CACHE = None


def _market_open_mins():
    global _OPEN_MINS_CACHE
    if _OPEN_MINS_CACHE is None:
        from .. import config
        _OPEN_MINS_CACHE = config.mins(config.MARKET_OPEN)
    return _OPEN_MINS_CACHE


def _coded_photo(ctx, d, need_fmv=False):
    """Lightweight photograph containing only the fields read by CODED rules (R-002..R-005, R-032)."""
    b = (ctx or {}).get("weather") or {}
    now = (ctx or {}).get("now_dt")
    mins_open = None
    expiry_day = None
    if now is not None:
        mins_open = round(now.hour * 60 + now.minute + now.second / 60.0 - _market_open_mins(), 2)
        try:
            dte = (date.fromisoformat(str(ctx.get("w0"))) - now.date()).days
        except (TypeError, ValueError):
            dte = None
        expiry_day = (dte == 0 if dte is not None else None)
    dir60_raw = b.get("dir60")
    out = {
        "mins_open": mins_open,
        "expiry_day": expiry_day,
        "er60": b.get("er60"),
        "dir60": (dir60_raw * d) if dir60_raw is not None else None,
        "breadth_dir": b.get("breadth_up") if d > 0 else b.get("breadth_dn"),
    }
    if need_fmv:
        fmv = b.get("fmv300")
        out["fmv300"] = (round(float(fmv) * d, 2) if (fmv is not None and math.isfinite(fmv)) else None)
    return out


def check(book, ctx, opt, why=None):
    """None if every rule on the book allows this entry; else the first refusal's text."""
    ids = (getattr(book, "p", None) or {}).get("rules") or ()
    if not ids:
        return None
    d = 1 if (opt or {}).get("rr") == "CE" else -1
    pattern = entry_pattern(book, ctx, why)
    if all(rid in CODED for rid in ids):
        w = _coded_photo(ctx, d, need_fmv=("R-032" in ids))
        for rid in ids:
            msg = CODED[rid](w, ctx, pattern)
            if msg:
                return msg
        return None
    from .weather import photo
    w = photo(ctx, d, opt, book)
    reg = register_rules()
    for rid in ids:
        msg = check_rule(rid, w, ctx, pattern, reg)
        if msg:
            return msg
    return None
