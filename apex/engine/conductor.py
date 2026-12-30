"""
The Conductor's account (docs/28 §7; owner, 8 Nov 2026: live on paper from 9 Nov, every other book in shadow).

One account, one position, all-in, buy-only. The POOL (apex/rules/pool.json, add-only, every entry dated) holds
book-plus-rule pairs. The Conductor never decides an entry or an exit itself: it MIRRORS the pool books.

  * Trigger. When a pool book fires (paper.request_entry stores its pending entry, with the weather photograph
    taken at the trigger second), the pair's rule is checked on that photograph (apex/engine/rules.py). If it passes
    and the Conductor is flat with no owner, that book becomes the OWNER of the account for this trade.
  * Priority on the same tick: full standing before low; then the higher test-day return per trade; then the fixed
    book order of the run (the engine's own book order, recorded in every manifest), so a replay repeats itself.
  * Fill. The owner book's own fill (first print after the trigger, paper.try_fill_entry) is the Conductor's fill:
    same contract, same price, the Conductor's own capital (its lots differ, its return per trade is the same).
    If the owner's entry lapses or is rejected, ownership is released at once and the reason is logged.
  * Hold and exit. While the owner book holds, the Conductor holds; the owner's exit (price and reason) is the
    Conductor's exit. So every pool book's state machine runs exactly as it does alone; the Conductor only copies.
  * Every trigger it could not take is logged with why: occupied (by which book, since when), pending, lost
    priority (to which book), rule blocked (which rule, which value), unaffordable; and once a minute while flat the
    standing reason (pool empty, no eligible trigger, data blackout, kill).

The pool is read AS OF the day: a row is in force from its `from` date through its `to` date (none = open), and the
latest row of a (book, rule) pair is that pair's state — so a promotion, a new return figure or a retirement is a new
dated row, never an edit, and a replay of an earlier day trades the pool as it stood then (APEX_POOL_ASOF=all
overrides that for an in-sample study, which the output then says). A released owner (lapsed, rejected,
unaffordable) frees the account on the same step, and the triggers that fired on that step are still admissible. apex/conductor/account_sim.py computes the same account offline from a run's saved trades; the two agree
to the trade (tests/test_conductor.py), the sim being the oracle for the engine path.
"""
import collections
import copy
import json
import math
import os
import re
from datetime import datetime

from .. import config
from ..book_names import short as _short_name
from . import avwap, paper, rules, summit

_SCALAR_TYPES = frozenset((int, float, str, bool, type(None)))


def _copy_position(source):
    """Deep-copy a fill without recursively visiting hundreds of immutable fields per account."""
    photo = source.get("weather_trig")
    if type(photo) is not dict or not all(type(k) is str for k in photo):
        return copy.deepcopy(source)
    # Each account gets a separate dict. Deep-copy nested evidence with the
    # same memo as the rest of the position to retain any internal aliases.
    snapshot = photo.copy()
    memo = {id(photo): snapshot}
    for k, v in photo.items():
        if type(v) not in _SCALAR_TYPES:
            snapshot[k] = copy.deepcopy(v, memo)
    return copy.deepcopy(source, memo)


EXIT_FILL_KEYS = ("fill_entry", "fill_exit", "fill_in", "fill_out", "fees_rs", "net_rs")
PATH_EVERY_S = 60.0     # 23 Dec: one "path" line a minute in the account's journal while it holds (from config.PAIR_FROM)
RISK_WAIT_S = 15.0                                # 24 Dec: no Nifty and no future price for this long before the account leaves a trade


def exit_fill(day, trade):
    """23 Dec (docs/187): what an account's "exit" journal row says about its own order-book fill. Only the row
    written when the account left WITH its source carried these, so a take-over, a no-underlying exit, the late take
    and every exit of an account that manages its own exits could not be re-priced from the journal. From
    config.PAIR_FROM every exit row of a true-fill trade carries them; an earlier day's journal is unchanged.
    Every exit row also says the best price of the hold: the last "path" line can be a minute old at the sale."""
    if not config.pair_on(day):
        return {}
    best = trade.get("best_prem")
    row = {"best_prem": round(float(best), 2) if best is not None else None}
    if trade.get("true_fill"):
        row.update((k, trade.get(k)) for k in EXIT_FILL_KEYS)
    return row


POOL = os.environ.get("APEX_POOL_FILE") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                                        "rules", "pool.json")   # APEX_POOL_FILE: a test / smoke pool
BOOK = "conductor"
STANDINGS = ("full", "low")


def load_pool(path=POOL):
    """The pool file. An unreadable file is an EMPTY pool that says why ("error"): pool_problems reports it, so
    config.validate() sees it, and the engine says at the day's start that the live account has no pool (15 Nov
    review: it used to read as a quiet empty pool that no check could tell from a deliberate one)."""
    try:
        with open(path, encoding="utf-8") as fh:
            pool = json.load(fh)
        if not isinstance(pool, dict):
            raise ValueError("the file is not a JSON object")
        return pool
    except (OSError, ValueError) as e:
        return {"entries": [], "error": f"{type(e).__name__}: {e}"}


def pool_problems(pool, variants=None, reg=None):
    """Why the pool file is not usable (empty list = fine). Every entry names a registered non-control book, a rule
    that can be checked (coded or in the register) or none, a standing, a from-date."""
    variants = config.VARIANTS if variants is None else variants
    real = reg is None                                  # the shipped register: also what only it can say
    reg = rules.register_rules() if reg is None else reg
    bad = []
    for i, d in enumerate(pool.get("activation_decisions") or []):
        if not isinstance(d, dict) or d.get("status") not in ("rejected", "approved"):
            bad.append(f"activation decision {i}: invalid status")
            continue
        try:
            datetime.strptime(d["from"], "%Y-%m-%d")
            if d["status"] == "rejected":
                datetime.strptime(d["baseline_asof"], "%Y-%m-%d")
                if d["baseline_asof"] >= d["from"]:
                    raise ValueError("baseline must precede activation")
        except (KeyError, TypeError, ValueError):
            bad.append(f"activation decision {i}: invalid date or baseline")
    if pool.get("error"):
        bad.append(f"the file is unreadable ({pool['error']}): the live account would have no pool")
    for i, e in enumerate(pool.get("entries") or []):
        b = e.get("book")
        if b not in variants or b in config.CONTROLS or b == BOOK:
            bad.append(f"entry {i}: book {b!r} is not a registered non-control variant")
        rid = e.get("rule")
        if rid is not None and rid not in rules.CODED and rid not in reg:
            bad.append(f"entry {i}: rule {rid!r} cannot be checked (not coded, not in the register)")
        elif rid is not None and rid in reg:
            bad.extend(f"entry {i}: {x}" for x in rules.rule_problems(reg[rid]))
            from .feature_quality import problems
            bad.extend(f"entry {i}: {x}" for x in problems(reg[rid]))
        if e.get("standing") not in STANDINGS:
            bad.append(f"entry {i}: standing {e.get('standing')!r} not in {STANDINGS}")
        if not isinstance(e.get("from"), str) or len(e["from"]) != 10:
            bad.append(f"entry {i}: 'from' must be a YYYY-MM-DD date")
        to = e.get("to")
        if to is not None and (not isinstance(to, str) or len(to) != 10 or to < str(e.get("from"))):
            bad.append(f"entry {i}: 'to' must be a YYYY-MM-DD date on or after 'from'")
        if e.get("tier") not in (None, 1, 2):
            bad.append(f"entry {i}: tier {e.get('tier')!r} must be 1 (main family) or 2 (filler)")
        if rid is not None and rid not in rules.CODED and rid in reg and not rules.checkable(reg[rid]):
            bad.append(f"entry {i}: rule {rid!r} has no check a machine can run: it would refuse every trigger")
        if e.get("ret_per_trade") is not None and not isinstance(e["ret_per_trade"], (int, float)):
            bad.append(f"entry {i}: ret_per_trade {e['ret_per_trade']!r} must be a number")
        if rid is not None and (reg.get(rid) or {}).get("withdrawn") and (e.get("to") is None):
            bad.append(f"entry {i}: rule {rid!r} was withdrawn ({str(reg[rid]['withdrawn'])[:60]} ...)")
    if real and rules.register_error():
        bad.append(f"the rule register is unreadable ({rules.register_error()}): rules are read from the last good copy")
    for pol, rid in (list(GUARDS.items()) + [(p, r) for p, (_b, r) in SHADOW_FILLERS.items() if r]) if real else ():
        if rid not in rules.CODED and (rid not in reg or not rules.checkable(reg[rid])):   # the shadow accounts' own rules
            bad.append(f"shadow account conductor_{pol}: rule {rid!r} cannot be checked")
        elif rid in reg:
            bad.extend(f"shadow account conductor_{pol}: {x}" for x in rules.rule_problems(reg[rid]))
            if reg[rid].get("withdrawn"):
                bad.append(f"shadow account conductor_{pol}: rule {rid!r} was withdrawn")
    for i, g in enumerate(pool.get("guards") or []):       # 16 Nov (docs/65): live guards, dated and add-only like entries
        rid = g.get("rule") if isinstance(g, dict) else None
        if rid is None or (rid not in rules.CODED and rid not in reg):
            bad.append(f"guard {i}: rule {rid!r} cannot be checked (not coded, not in the register)")
            continue
        if rid in reg:
            bad.extend(f"guard {i}: {x}" for x in rules.rule_problems(reg[rid]))
            from .feature_quality import problems
            bad.extend(f"guard {i}: {x}" for x in problems(reg[rid]))
            if rid not in rules.CODED and not rules.checkable(reg[rid]):
                bad.append(f"guard {i}: rule {rid!r} has no check a machine can run: it would refuse every trigger of its tier")
            if reg[rid].get("withdrawn") and g.get("to") is None:
                bad.append(f"guard {i}: rule {rid!r} was withdrawn")
        if g.get("tier") not in (None, 1, 2):
            bad.append(f"guard {i}: tier {g.get('tier')!r} must be 1 (main family) or 2 (filler)")
        if not isinstance(g.get("from"), str) or len(g["from"]) != 10:
            bad.append(f"guard {i}: 'from' must be a YYYY-MM-DD date")
        to = g.get("to")
        if to is not None and (not isinstance(to, str) or len(to) != 10 or to < str(g.get("from"))):
            bad.append(f"guard {i}: 'to' must be a YYYY-MM-DD date on or after 'from'")
    return bad


def activation_decision(pool, day):
    """Latest dated acceptance verdict; keeps rejected proposals as auditable rows."""
    rows = [d for d in pool.get("activation_decisions", []) if isinstance(d, dict) and str(d.get("from", "9999")) <= day]
    return max(enumerate(rows), key=lambda x: (x[1]["from"], x[0]))[1] if rows else None


def _accepted_day(pool, day, asof):
    d = activation_decision(pool, day) if asof != "all" else None
    return d["baseline_asof"] if d and d.get("status") == "rejected" else day


def active_guards(pool, day, asof=None):
    """16 Nov (docs/65): the pool's LIVE guards on `day`, as [(rule id, tier)]. A guard is one more register rule that
    every member of that tier must pass, on top of the member's own rule: the way an entry check found by the evening
    search goes live without touching the books. Rows live in the pool file under "guards", dated and add-only: the
    row of a rule id with the latest `from` on or before the day is its state, and a `to` date ends it.
    asof='YYYY-MM-DD' reads them as of that date (an old tape run with tomorrow's pool); asof='all' ignores dates."""
    asof = asof if asof is not None else os.environ.get("APEX_POOL_ASOF", "")
    if asof and asof != "all" and len(asof) == 10:
        day, asof = asof, ""
    day = _accepted_day(pool, day, asof)
    last = {}
    for g in pool.get("guards") or []:
        if not isinstance(g, dict) or not g.get("rule"):
            continue
        frm = str(g.get("from") or "")
        if asof != "all" and frm > day:
            continue
        if g["rule"] not in last or frm >= str(last[g["rule"]].get("from") or ""):
            last[g["rule"]] = g
    return [(rid, tier_of(g)) for rid, g in last.items() if asof == "all" or g.get("to") is None or day <= g["to"]]


def active_entries(pool, day, asof=None):
    """The pool as of `day` (docs/34 F03: one state per pair per day). An entry is in force from its `from` date
    through its `to` date (inclusive; no `to` = open-ended). When several rows of the same (book, rule) pair are in
    force on the day, the one with the latest `from` is the pair's state (so a promotion, a new return figure or a
    retirement is a NEW dated row, never an edit of an old one, and a replay of an earlier day sees the pool as it
    stood then). asof='all': every row, latest per pair, in-sample. asof='YYYY-MM-DD' (16 Nov): the pool as it stood
    on THAT date, whatever the day, so a replay of an old tape can run a later pool (retirements included)."""
    asof = asof if asof is not None else os.environ.get("APEX_POOL_ASOF", "")
    if asof and asof != "all" and len(asof) == 10:
        day, asof = asof, ""
    day = _accepted_day(pool, day, asof)
    latest = {}
    for i, e in enumerate(pool.get("entries") or []):
        frm = e.get("from") or "9999"
        if asof != "all" and frm > day:
            continue
        k = (e.get("book"), e.get("rule"))
        if k not in latest or frm >= latest[k][0]:          # the latest row that has begun is the pair's state ...
            latest[k] = (frm, i, e)
    out = []
    for _f, i, e in sorted(latest.values(), key=lambda x: x[1]):
        to = e.get("to")                                     # ... and only THEN is its end date applied: an expired
        if asof == "all" or to is None or day <= to:         # latest row retires the pair; it never revives an older row
            out.append(e)
    return out


def acct_items(trades, now_s, rr=None):
    """16 Nov (docs/65): the ACCOUNT's own day so far, as photograph items a pool rule can check. `trades` = the
    account's closed trades today, oldest first (the engine's cb.trades, or the offline simulator's `taken`).
    A pool book's photograph describes that book's day; a rule such as "no third entry after two losses" is about the
    account. The same function serves the engine (Conductor.step) and apex/conductor/account_sim, so they agree."""
    tr = [t for t in (trades or []) if t.get("pnl_rs") is not None]
    out = {"acct_n_today": float(len(tr)), "acct_losses_today": float(sum(1 for t in tr if t["pnl_rs"] < 0)),
           "acct_wins_today": float(sum(1 for t in tr if t["pnl_rs"] > 0)),
           "acct_ret_today": round(100.0 * sum(float(t["pnl_rs"]) for t in tr) / float(config.START_CAPITAL), 3)}
    streak = 0
    for t in reversed(tr):
        s = 1 if t["pnl_rs"] > 0 else (-1 if t["pnl_rs"] < 0 else 0)
        if s == 0 or (streak and (s > 0) != (streak > 0)):
            break
        streak += s
    out["acct_streak"] = float(streak)
    if now_s is not None:                               # minutes with nothing held: since the last exit, or since 09:15
        d = datetime.fromtimestamp(float(now_s), config.IST)
        since = d.replace(hour=9, minute=15, second=0, microsecond=0).timestamp()
        outs = [float(t["t_out"]) for t in tr if t.get("t_out") is not None]
        out["acct_idle_min"] = round((float(now_s) - max(outs + [since])) / 60.0, 2)
    if tr:
        last = tr[-1]
        out["acct_last_ret"] = float(last.get("ret_pct") or 0.0)
        if last.get("t_out") is not None and now_s is not None:
            out["acct_mins_since_exit"] = round((float(now_s) - float(last["t_out"])) / 60.0, 2)
        if rr is not None and last.get("rr") is not None:
            out["acct_last_same_side_lost"] = 1.0 if (last.get("rr") == rr and last["pnl_rs"] < 0) else 0.0
    return out


def delta_block(w, t=None):
    """16 Nov (docs/65): the owner's at-or-in-the-money rule at the account. None = allowed, else the refusal text.
    w = the trigger photograph (its "delta"); t = the trade or pending entry (its "delta_in"), used when the photograph
    has no delta. One function for the engine (Conductor.step) and apex/conductor/account_sim."""
    line = float(getattr(config, "CONDUCTOR_MIN_DELTA", 0.0) or 0.0)
    if line <= 0:
        return None
    d = (w or {}).get("delta")
    if d is None and t is not None:
        d = t.get("delta_in")
    try:
        d = abs(float(d))
    except (TypeError, ValueError):
        return None
    if d != d:                                          # not a number: unknown, and an unknown delta is never refused
        return None
    ds = f"{d:.6f}".rstrip("0").rstrip(".")             # 0.519 or 0.5199 must not print as "0.52 is under 0.52"
    return None if d >= line - 1e-9 else f"account rule: |delta| {ds} is under {line:.2f} (at or in the money only)"


def _rr_of(pe):
    """CE / PE from a pending entry or a trade (its own field, else the contract key)."""
    rr = pe.get("rr")
    if rr:
        return rr
    try:
        return str(pe.get("key")).split("|")[4]
    except IndexError:
        return None


def priority_key(e, order):
    """Same-tick priority (docs/28 §7): full standing first, higher test-day return per trade, then book order.
    15 Nov (review): a shadow account's own extra books (shadow_members, never a pool.json row) always come last,
    as the engine account lists them, so apex/conductor/account_sim orders a same-tick tie the same way."""
    try:
        r = float(e.get("ret_per_trade") or 0.0)
    except (TypeError, ValueError):                     # pool_problems reports it; a sort must never stop the day's start
        r = 0.0
    return (tier_of(e), 0 if e.get("standing") == "full" else (2 if e.get("shadow") else 1),
            -r, order.get(e.get("book"), 10 ** 6), str(e.get("rule") or ""))


def benched_member(m):
    """True for a member the fillers' bench applies to: a tier-2 row, unless the row says "bench": False (the extra
    books of the older shadow accounts). One function for the engine and the offline twin."""
    return tier_of(m) == 2 and (m or {}).get("bench", True) is not False


def may_take_over(m):
    """16 Nov (review). Only a main-family member (tier 1) takes the account from a filler: in the engine's take-over
    and hand-over, and in the offline twin. One function so the two cannot drift."""
    return tier_of(m) == 1


def tier_of(e):
    """16 Nov (docs/65): 1 = the main family (default), 2 = a filler. A filler trades while the main family is silent;
    a main-family trigger takes the account over from a filler (Conductor._takeover). Tier 1 wins every same-tick tie."""
    try:
        return 2 if int((e or {}).get("tier") or 1) >= 2 else 1
    except (TypeError, ValueError):
        return 1


def _torn_tail(path):
    """True when the file exists and its last line has no end (its writer was killed in the middle of it)."""
    try:
        with open(path, "rb") as fh:
            fh.seek(-1, os.SEEK_END)
            return fh.read(1) != b"\n"
    except OSError:                                     # no file yet, or an empty one
        return False


class Conductor:
    def __init__(self, day, book_order, pool=None, pool_path=POOL, asof=None, log_dir=None, name=BOOK, **kw):
        self.day = day
        self.name = name                               # 13 Nov: the account's book name (shadow Conductors log apart)
        self.regime_mode = kw.get("regime_mode", False) or getattr(config, "VARIANTS", {}).get(name or BOOK, {}).get("regime_mode", False)
        self.pool = load_pool(pool_path) if pool is None else pool
        self.asof = asof if asof is not None else os.environ.get("APEX_POOL_ASOF", "")
        self.order = {n: i for i, n in enumerate(book_order)}
        ents = active_entries(self.pool, day, self.asof)
        self.members = sorted(ents, key=lambda e: priority_key(e, self.order))
        self.guards = active_guards(self.pool, day, self.asof)   # 16 Nov: live guards, one more rule for a whole tier
        self._rows, self._in_step = [], False          # 16 Nov (review): the step's log rows, written in one append
        self._keep_log_open = False
        self._log_handle = None
        self.reason = "pool empty" if not self.members else "flat: no eligible trigger"
        self.log_dir = log_dir if log_dir is not None else config.PAPER_DIR
        self._reason_t = None
        self.events = 0
        self.recent = collections.deque(maxlen=5)    # 13 Nov: the voice's last events (display only)
        # 16 Dec (owner: "I don't see any leader getting fired"): a refused signal made no sound and left no trace on
        # the screen, so a day of refusals looked like a day of no signals. Today's refusals, for the account panel
        # (display only). Read back from the day's log after a restart.
        self.refused = []
        self._load_refused()

    # ── log ────────────────────────────────────────────────────────────────
    def describe(self):
        """Lines for the day's first log: the live guards, and whether each filler may trade today by its own record."""
        out = []
        if getattr(self, "regime_mode", False):
            if str(self.day or "") >= REGIME_V4_FROM:
                out.append("REGIME V4 active: all sessions trade ts_c20_9y (c20_9y with the +60 % expiry take-profit and the 15-minute stall exit) + spot_orb45 (10% hard stop) + apex_edge; "
                           "the falling-knife refusal applies to apex_edge only.")
                if str(self.day or "") >= REGIME_NOISE_FROM:
                    out.append("From 3 Dec the account also trades noise_brk (the noise-area breakout, normal days only), last in the order: it takes the account only while it is flat.")
            elif str(self.day or "") >= REGIME_V3_FROM:
                out.append("REGIME V3 active: all sessions trade spot_orb45 (20% hard stop, AM<=13:00, vz<=3.5) + apex_edge with domino falling-knife and post-target cooldown guards.")
            elif str(self.day or "") >= REGIME_V2_FROM:
                out.append("REGIME V2 active: expiry sessions trade spot_orb45 + apex_edge; normal sessions trade apex_edge + t28_dur20 + t28_fill with quant risk gates.")
            else:
                out.append("REGIME MODE active: expiry sessions trade c20 breakout pool; normal sessions trade t28 duo with quant risk gates.")
        verdict = activation_decision(self.pool, self.day)
        if verdict and verdict.get("status") == "rejected" and not self.asof:
            out.append(f"Candidate activation rejected: using pool as of {verdict['baseline_asof']}. {verdict.get('reason', '')}")
        if self.asof == "all" and any(e.get("to") for e in self.pool.get("entries") or []):
            # 16 Nov (review): "all" ignores end dates, so rows retired on 16 Nov are back beside their replacements
            out.append("APEX_POOL_ASOF=all ignores end dates: retired rows are in this pool again, which is no pool that "
                       "ever traded. To run a later pool on an old tape use APEX_POOL_ASOF=<its date>")
        if self.guards:
            out.append("live guards: " + ", ".join(f"{rid} on tier {tier}" for rid, tier in self.guards))
        if any(tier_of(m) == 2 for m in self.members) and not (_bench_file(BENCH_SEED).get("books")):
            out.append(f"BENCH RECORD MISSING OR UNREADABLE ({BENCH_SEED}): every filler trades as if it had no record")
        for m in self.members:
            if tier_of(m) != 2:
                continue
            for expiry in (False, True):
                try:
                    ok, why = bench_verdict(m["book"], self.day, expiry)
                except Exception as e:
                    ok, why = True, f"{m['book']}: bench record unreadable ({type(e).__name__}); not benched"
                out.append(f"bench, if today is {'an expiry' if expiry else 'a normal'} day for the option: "
                           + ("in" if ok else "OUT") + " · " + why)
        return out

    REFUSED_MAX = 200

    # log events that are a pool signal the account did not take. 25 Dec: also a signal it took and then gave up
    # (no price in time, not affordable); that one used to leave the screen without a line.
    NOT_TAKEN = ("rule_block", "occupied", "pending", "release", "unaffordable")
    # why it was given up (paper.try_fill_entry, _await_fill, _open) in plain words for the list; the first match wins
    GIVEN_UP = (("unaffordable", "the money was not enough for one lot"), ("kill switch", "the kill switch was on"),
                ("data gap", "market data was interrupted"), ("engine", "the engine was too slow to buy in time"),
                ("no print", "no new price came in time"),
                ("restarted", "the engine restarted while it waited for a price"))

    def _note_refused(self, row):
        """one signal the account did not take into the day's list (display only, never raises): time, book, side,
        strike, why. 17 Dec: a signal that came while the account was in another trade is listed too (the owner could
        not see the Opening range put of 16 Dec 12:21 anywhere), and two signals on different strikes are two lines."""
        try:
            key = str(row.get("key") or "").split("|")
            why = row.get("why")
            if row.get("event") == "occupied":
                why = f"account already in a trade (via {row.get('by') or 'another book'})"
            elif row.get("event") == "pending":
                why = f"account was buying another signal (of {row.get('by') or 'another book'})"
            elif row.get("event") in ("release", "unaffordable"):
                why = next((plain for mark, plain in self.GIVEN_UP if mark in str(why)), why)
            new = {"time": row.get("time"), "t": row.get("t"), "book": row.get("book"),
                   "side": key[-1] if key and key[-1] in ("CE", "PE") else None,
                   "strike": key[-2] if len(key) >= 2 else None, "why": str(why or "")[:200]}
            last = self.refused[-1] if self.refused else None
            if (last and last["book"] == new["book"] and last["side"] == new["side"] and last["why"] == new["why"]
                    and last["strike"] == new["strike"]
                    and new["t"] is not None and last.get("t") is not None and float(new["t"]) - float(last["t"]) < 60.0):
                return                                  # the same refusal repeating on the next steps is one line
            self.refused.append(new)
            del self.refused[:-self.REFUSED_MAX]
        except Exception:                               # noqa: BLE001
            pass

    def _load_refused(self):
        try:
            if not self.log_dir:
                return
            p = os.path.join(self.log_dir, f"{self.name}_{self.day}.jsonl")
            if not os.path.exists(p):
                return
            with open(p, encoding="utf-8") as fh:
                for line in fh:
                    if any(f'"{e}"' in line for e in self.NOT_TAKEN):
                        try:
                            row = json.loads(line)
                        except ValueError:
                            continue
                        if row.get("event") in self.NOT_TAKEN:
                            self._note_refused(row)
        except Exception:                               # noqa: BLE001
            self.refused = []

    def _log(self, ctx, event, **kw):
        row = {"t": ctx.get("now_s"), "time": ctx["now_dt"].strftime("%H:%M:%S") if ctx.get("now_dt") else None,
               "event": event}
        row.update(kw)
        self.events += 1
        # Presentation counters since startup. Count actual policy events, not feature flags.
        if event in ("entry_model", "entry_declined", "opposing_turn", "management", "pressure_unfilled",
                     "pressure_expired", "pressure_superseded", "entry", "exit", "rule_block", "occupied", "pending",
                     "lost_priority", "release", "unaffordable", "owner"):
            counters = self.__dict__.setdefault("_ui_activity", {})

            def count(label):
                counters[label] = counters.get(label, 0) + 1

            if event == "management":
                count("plan_owned" if kw.get("plan") in ("premium", "structure", "hold") else "source_owned")
            else:
                count(event)
            if event == "entry_model":
                reading, status = kw.get("reading") or {}, kw.get("status")
                fallback = reading.get("action") in ("fallback", "error")
                if fallback:
                    count("fallback")
                if status == "eligible":
                    count("entry_eligible")
                    if fallback:
                        count("entry_eligible_fallback")
                    if reading.get("protected_override"):
                        count("entry_protected_override")
                elif status == "blocked upstream":
                    count("entry_blocked")
                elif status == "not evaluated by Summit":
                    count("entry_displaced")
            elif event == "opposing_turn" and kw.get("losing") and kw.get("agreed"):
                count("pressure_armed")
            elif event == "exit" and kw.get("reason") == "SUMMIT opposing pressure":
                count("pressure_filled")
        if event in self.NOT_TAKEN:
            self._note_refused(row)
        if event not in ("flat", "summit", "path"):   # 16 Dec: "summit" is the check's own record, not an event to show
            self.recent.append({k: row.get(k) for k in ("time", "event", "book", "key", "why", "reason", "ret_pct")})
        if self.log_dir:
            self._rows.append(json.dumps(row, default=str))
            if not self._in_step:                       # a row logged outside a step is written at once
                self._flush()

    def _close_handle(self):
        fh, self._log_handle = self._log_handle, None
        if fh is not None:
            try:
                fh.close()
            except OSError:
                pass

    def keep_log_open(self, enabled):
        """Only the running live engine owns a file for the session. Other callers keep one-shot appends."""
        self._keep_log_open = enabled
        if not enabled:
            self._close_handle()
            if self._rows:  # last chance to write a batch retried after a sharing violation
                self._flush()

    def _flush(self):
        """Write this step's rows in ONE append. 16 Nov (review): a family trigger makes each of 22 accounts log five
        rows or more on the step that starts the entry's wait for its print; one file open a row cost 0.9 to 2 s there."""
        rows, self._rows = self._rows, []
        if not rows or not self.log_dir:
            return
        size = None
        try:
            path = os.path.join(self.log_dir, f"{self.name}_{self.day}.jsonl")
            batch = "\n".join(rows) + "\n"
            if not self.__dict__.get("_tail_seen"):     # 24 Dec: a process killed inside a write leaves half a line;
                if _torn_tail(path):                    # this start's first row must not be glued to it
                    batch = "\n" + batch
                self._tail_seen = True
            if self._keep_log_open:
                fh = self._log_handle
                if fh is None or fh.closed or fh.name != path:
                    self._close_handle()
                    fh = self._log_handle = open(path, "a", encoding="utf-8")
                size = os.fstat(fh.fileno()).st_size
                fh.write(batch)
                fh.flush()   # one visible append per step, never defer the audit trail
            else:
                with open(path, "a", encoding="utf-8") as fh:
                    size = os.fstat(fh.fileno()).st_size
                    fh.write(batch)
        except OSError:
            self._close_handle()
            self._tail_seen = False                     # look at the file's end again before the next append
            if size is not None:                        # 24 Dec: closing can still write what the failed flush left, and
                try:                                    # these rows are written again: take the first attempt back
                    os.truncate(path, size)
                except OSError:
                    pass                                # it stays; the next append starts on its own line
            self._rows = (rows + self._rows)[-2000:]    # a locked file: the rows wait for the next step's append

    def _standing_reason(self, ctx, text):
        """The dashboard reason while flat; written to the log once a minute or when it changes."""
        changed = text != self.reason
        self.reason = text
        now = ctx.get("now_s") or 0.0
        if changed or self._reason_t is None or now - self._reason_t >= 60.0:
            self._reason_t = now
            self._log(ctx, "flat", why=text)

    # ── one engine step, after every pool book has run ─────────────────────
    def step(self, cb, books, ctx):
        """cb = the Conductor's own Book. Returns ("entry", pos) | ("exit", trade) | ("owner", info) | None.
        Whatever the step logs is written in one append when it ends (see _flush)."""
        self._in_step = True
        try:
            if not config.SUMMIT_LIVE_PARALLEL or self.name not in config.live_books(self.day):
                return self._step(cb, books, ctx)
            before, closed = cb.pos, len(cb.trades)
            result = self._step(cb, books, ctx)
            # A close and a new entry can share one step. The result alone may
            # mention only the second event. Capture each account's own fills.
            if cb.pos is not before and cb.pos is not None:
                cb.pos["live_buy"] = _live_depth(self.name, cb.pos, ctx, "buy")
            for i in range(closed, len(cb.trades)):
                t = cb.trades[i]
                if t.get("pressure_at") is not None and t.get("reason") != "SUMMIT opposing pressure":
                    self._log(ctx, "pressure_superseded", book=t.get("src"), key=t.get("key"),
                              reason=t.get("reason"), signal=t["pressure_at"])
                t["live_sell"] = _live_depth(self.name, t, ctx, "sell")
            return result
        finally:
            self._in_step = False
            self._flush()

    def _step(self, cb, books, ctx):
        now = ctx["now_s"]
        fired = self._fired(books, now)
        if _since(self.day, "2026-11-18"):
            waiting = cb.ctl.pop("takeover_wait", ())
            for m, pe in waiting:
                if ctx.get("risk_only"):
                    continue
                src = books.get(m["book"])
                pending = src.ctl.get("pending_entry") if src else None
                spos = src.pos if src else None
                if pending and pending.get("t") == pe["t"]:
                    cb.ctl.setdefault("takeover_wait", []).append((m, pe))
                elif spos and spos.get("trigger_t") == pe["t"] and spos.get("t_in") == now:
                    fired.append((m, dict(pe, filled=True)))
                else:
                    self._log(ctx, "takeover_cancelled", book=m["book"], why="replacement did not fill on this step; original position retained")
            if fired:
                fired.sort(key=lambda pair: self.members.index(pair[0]))
        # the register is read only on a step with a trigger: reading it costs a file stat, and 22 accounts step on
        # every tick (16 Nov: measured 4 ms a tick when every account read it on every step)
        reg = rules.register_rules() if fired else None
        if fired and rules._REG.get("error") and rules._REG["error"] != getattr(self, "_reg_err", None):
            self._reg_err = rules._REG["error"]         # 16 Nov (second review): the engine process must say so itself
            self._log(ctx, "register_error", why=f"the rule register could not be read ({self._reg_err}): the last good "
                                                 f"copy is in force")
        chosen = None                                  # a main-family trigger already checked and promised the account
        # A. holding: follow the owner book's position; if it closed this step, fall through to C (a trigger on
        #    the very step of the exit is not lost)
        exited = None
        if cb.pos:
            held_by, since = cb.pos.get("src"), cb.pos.get("time_in")
            exited = self._follow(cb, books, ctx)
            if not ctx.get("risk_only"):
                self._risk_since = None
            if exited is None and ctx.get("risk_only"):
                exited = self._risk_exit(cb, books, ctx, held_by)                # 16 Nov (review): no underlying price
            if exited is None:
                exited = self._own_exit(cb, books, ctx, held_by)                 # 15 Dec: the account's own exit rule
            if exited is None and fired:
                exited, chosen = self._takeover(cb, books, ctx, fired, reg, held_by)   # 16 Nov (docs/65)
            if exited is None:
                for m, pe in fired:
                    self._log(ctx, "occupied", book=m["book"], rule=m.get("rule"), key=pe.get("key"), by=held_by, since=since)
                mark = getattr(self, "_path_mark", None)       # 23 Dec: the held trade's path, one line a minute
                if (mark is None or mark[0] != cb.pos.get("t_in") or now - mark[1] >= PATH_EVERY_S) and config.pair_on(self.day):
                    self._path(cb, ctx)
                return None
            fired = [(m, pe) for m, pe in fired if m["book"] != held_by]   # the book that just closed cannot re-fire this step
        # B. an owner's entry is pending its first print
        own = cb.ctl.get("owner")
        if own and fired and int(own.get("tier") or 1) >= 2:
            chosen = self._handover(cb, books, ctx, fired, reg, own)       # 16 Nov (review): the main family before a filler's fill
            if chosen is not None:
                own = None
        if own:
            res = self._await_fill(cb, books, ctx, own)
            if res is not None or cb.ctl.get("owner"):
                # filled, or still waiting for the owner's print: other triggers of this step cannot be taken
                for m, pe in fired:
                    if not (m["book"] == own["book"] and pe.get("t") == own["t"]):
                        self._log(ctx, "pending" if res is None else "occupied", book=m["book"], rule=m.get("rule"),
                                  key=pe.get("key"), by=own["book"])
                return res
            # released (lapsed, rejected, unaffordable): the account is flat again on THIS step, so the triggers that
            # fired on it are still admissible (docs/34 F01) — only the released entry itself is spent
            fired = [(m, pe) for m, pe in fired if not (m["book"] == own["book"] and pe.get("t") == own["t"])]
        # C. flat: the first eligible trigger takes the account
        if not self.members:
            self._standing_reason(ctx, "pool empty")
            return exited
        if (ctx.get("blackout") or {}).get("on"):
            self._standing_reason(ctx, "flat: data blackout")
            return exited
        if not fired:
            self._standing_reason(ctx, "flat: no eligible trigger")
            return exited
        eligible = []
        for m, pe in fired:                            # self.members is already in priority order
            if chosen is not None and m is chosen[0] and pe is chosen[1]:
                continue                               # checked BEFORE the filler was let go: never asked a second time
            msg = self._check(m, pe, cb, books, ctx, reg)
            if msg:
                self._log(ctx, "rule_block", book=m["book"], rule=m.get("rule"), key=pe.get("key"), trigger=pe.get("t"), why=msg)
            else:
                eligible.append((m, pe))
        if chosen is not None:                         # the trigger the filler was let go for takes the account
            eligible.insert(0, chosen)
        if not eligible:
            self._standing_reason(ctx, "flat: trigger blocked by its rule")
            return exited
        m, pe = eligible[0]
        for m2, pe2 in eligible[1:]:
            self._log(ctx, "lost_priority", book=m2["book"], rule=m2.get("rule"), key=pe2.get("key"), trigger=pe2.get("t"), to=m["book"])
        own = {"book": m["book"], "rule": m.get("rule"), "standing": m.get("standing"), "t": pe["t"],
               "time": pe.get("time"), "key": pe["key"], "why": pe.get("why"), "tier": tier_of(m)}
        cb.ctl["owner"] = own
        self._log(ctx, "owner", **own)
        self.reason = f"entry pending via {m['book']}: {pe.get('why')}"
        if (chosen is not None or pe.get("filled")) and _since(self.day, "2026-11-18"):
            return self._await_fill(cb, books, ctx, own) or exited or ("owner", own)
        return exited or ("owner", own)

    def _path(self, cb, ctx):
        """23 Dec (docs/187): where the held trade stands, once a minute, into the account's journal (event "path"),
        so an exit rule can later be studied on the account's own minute-by-minute record instead of a rebuilt tape.
        bid = what the whole position could be sold for on the visible order book now (bid_basis "sweep"), else the
        best bid ("top"). ret_pct is on the rule's entry price at the last trade; acct_pct is on the account's own
        purchase price at that bid. A record only: it decides nothing, it never raises, and it is written with the
        step's other rows in the journal's one append."""
        pos = cb.pos
        now = ctx.get("now_s")
        self._path_mark = (pos.get("t_in"), now)
        try:
            o = (ctx.get("by_key") or {}).get(pos["key"]) or {}
            entry = float(pos["entry"])
            last = o.get("ltp") or pos.get("last")
            top = o.get("bid")
            from .summit_entry import visible_bid
            bid = visible_bid(ctx, o, pos.get("qty", 0)) if o else None
            basis = "sweep" if bid is not None else ("top" if top else None)
            if bid is None:
                bid = top or None
            best = pos.get("best_prem")
            row = {"book": pos.get("src"), "key": pos["key"], "bid": round(float(bid), 2) if bid else None,
                   "bid_basis": basis, "last": round(float(last), 2) if last else None,
                   "best_prem": round(float(best), 2) if best else None,
                   "ret_pct": round(100.0 * (float(last) / entry - 1.0), 2) if last and entry > 0 else None,
                   "held_s": round(now - float(pos["t_in"]), 1), "age": o.get("age")}
            if pos.get("true_fill") and bid and pos.get("fill_entry"):
                row["acct_pct"] = round(100.0 * (float(bid) / float(pos["fill_entry"]) - 1.0), 2)
            self._log(ctx, "path", **row)
        except Exception:                               # noqa: BLE001  (a record: never a reason to stop the step)
            pass

    def _check(self, m, pe, cb, books, ctx, reg):
        """Every yes/no the account applies to one pool trigger: None = eligible, else the refusal text. The owner's
        at-or-in-the-money rule, then the member's register rule on the photograph (with the account's own day in it),
        then the account's policy (admit)."""
        dl = pe
        if (pe.get("weather_trig") or {}).get("delta") is None and pe.get("delta_in") is None:
            # no delta in the photograph (it could not be taken): the option's own delta from the live chain, so the
            # line is still applied; the offline twin reads the trade's delta at the fill in the same case
            dl = {"delta_in": ((ctx.get("by_key") or {}).get(pe.get("key")) or {}).get("delta")}
        msg = delta_block(pe.get("weather_trig"), dl)      # 16 Nov: the owner's at-or-in-the-money rule, every member
        if not msg and benched_member(m):                  # 16 Nov: a filler trades only while its own record allows
            msg = self._benched(m["book"], _expiry_of(pe) == self.day)
        mine = [m["rule"]] if m.get("rule") else []
        mine += [rid for rid, tier in self.guards if tier == tier_of(m)]     # 16 Nov: the pool's live guards for this tier
        if not msg and mine:
            rid = mine[0]
            try:
                w = dict(pe.get("weather_trig") or {}, **rules.derived(pe.get("weather_trig")),
                         **acct_items(cb.trades, ctx["now_s"], _rr_of(pe)))   # + worked-out items + the account's day
                pattern = rules.entry_pattern(books[m["book"]], ctx, pe.get("why"))
                for rid in mine:
                    msg = rules.check_rule(rid, w, ctx, pattern, reg)
                    if msg:
                        break
            except Exception as e:
                # 16 Nov (second review): a rule that cannot be evaluated (a word where a number was expected, ...)
                # refuses ITS member and is said so in the log. It must never abort the step: after a take-over's
                # sale that would leave the account flat with no owner.
                msg = f"{rid}: the check could not be run ({type(e).__name__}): refused"
        if not msg:
            msg = self.admit(m, pe, cb, books, ctx)  # 13 Nov: None in the live Conductor (shadow policies below)
        return msg

    def _benched(self, book, expiry):
        """None if the filler may trade today's kind of day, else the bench text. Worked out once a day per kind."""
        cache = self.__dict__.setdefault("_bench", {})
        k = (book, bool(expiry))
        if k not in cache:
            try:
                ok, why = bench_verdict(book, self.day, expiry)
            except Exception as e:                         # a broken record never stops the account: the book stays in
                ok, why = True, f"{book}: bench record unreadable ({type(e).__name__}); not benched"
            cache[k] = (ok, why)
        ok, why = cache[k]
        return None if ok else why

    def _sale_price(self, ctx, pos, require_depth=False):
        """(price, quote row) at which the account can leave `pos` NOW, or (None, row): the held option's bid when the
        chain has one, else its last traded price, and only from a quote no older than config.EXIT_QUOTE_STALE_S.
        16 Nov (review): a take-over happens on a move, usually against the filler's side, and the last print can
        predate that move; the bid is what an immediate sale gets."""
        o = (ctx.get("by_key") or {}).get(pos["key"])
        if not (o is not None and o.get("ltp") and o.get("age") is not None and 0 <= o["age"] <= config.EXIT_QUOTE_STALE_S):
            return None, o
        ltp = float(o["ltp"])
        if not math.isfinite(ltp) or ltp <= 0:
            return None, o
        try:
            bid = float(o.get("bid") or 0.0)
        except (TypeError, ValueError):
            bid = 0.0
        from .summit_entry import visible_bid
        swept = visible_bid(ctx, o, pos.get("qty", 0))
        if swept is not None:
            return swept, o
        if require_depth and ("entry_snap" in ctx or "_m" in ctx):
            return None, o
        # Emergency flattening must still run on a lost depth feed. The
        # independent depth ledger explicitly withholds its estimate then.
        # a bid under half the last price is a resting junk order or a torn quote, not what a sale would get
        return (bid if math.isfinite(bid) and bid >= 0.5 * ltp else ltp), o

    def _takeover(self, cb, books, ctx, fired, reg, held_by):
        """16 Nov (owner: "apply more books when the system is idle"; docs/65). The account holds a FILLER's trade
        (tier 2) and a MAIN-family book fires an eligible trigger: the account sells its filler trade now and the
        main-family trigger takes the account in this same step. Without this a filler that is holding makes the
        account miss the main family's trade, and on the recorded sessions that cost more than the fillers earn.
        Needs a fresh quote on the held option; never in a blackout; never while the filler's own exit is already in
        flight. Returns (("exit", trade), (member, pending entry)) or (None, None): no take-over, and the caller logs
        the trigger as occupied. The chosen trigger was checked here, BEFORE the sale, and is not checked again after
        it (a rule that reads the account's own day could say yes before the sale and no after it). The filler book
        itself keeps its own position: only the account leaves.
        Historical policy through 17 Nov sells at the trigger. From 18 Nov the original trade stays open until an
        eligible replacement actually fills. Pending alternatives are tracked; confirmed fills win before pending
        triggers, with pool priority among confirmed fills. A same-contract trigger keeps the existing owner and
        exit rules. An unaffordable replacement or missing sale quote leaves the original position untouched."""
        pos = cb.pos
        flip = getattr(self, "policy", None) == FLIP_POLICY and tier_of(pos) < 2      # 12 Dec: the switch (shadow "fl")
        if (tier_of(pos) < 2 and not flip) or (ctx.get("blackout") or {}).get("on") or pos.get("pending") or pos.get("unresolved"):
            return None, None
        px_now = self._sale_price(ctx, pos)[0] if flip else None
        ok = [(m, pe) for m, pe in fired if may_take_over(m) and m["book"] != held_by
              and (not flip or flip_ok(pos, m, pe, px_now))
              and self._check(m, pe, cb, books, ctx, reg) is None]
        if not ok:
            return None, None
        if _since(self.day, "2026-11-18"):
            ready = []
            for member, pe in ok:
                if pe.get("key") == pos.get("key"):
                    self._log(ctx, "takeover_skipped", book=held_by, to=member["book"], why="same contract: retain existing owner and avoid churn")
                    continue
                source = books[member["book"]].pos
                if source and source.get("trigger_t", source.get("t_in")) == pe["t"]:
                    ready.append((member, pe))
                else:
                    cb.ctl.setdefault("takeover_wait", []).append((member, pe))
                    self._log(ctx, "takeover_wait", book=held_by, to=member["book"], why="keep current trade until replacement fill")
            if not ready:
                return None, None
            ok = ready
        m = ok[0][0]
        source = books[m["book"]].pos
        px, o = self._sale_price(ctx, pos, require_depth=True)
        if px is None:
            self._log(ctx, "takeover_skipped", book=held_by, to=m["book"], key=pos["key"], why="no fresh full-size quote on the held option")
            return None, None
        if _since(self.day, "2026-11-18"):
            available = cb.capital + (px - pos.get("fill_entry", pos["entry"])) * pos["qty"]
            if pos.get("true_fill"):                   # 23 Dec: the sale and the next purchase both pay charges
                from .summit_entry import fees as _fees
                available -= (float(pos.get("buy_fee") or 0.0) + _fees(pos["qty"], px * pos["qty"], False, self.day)
                              + _fees(config.LOT_SIZE, float(source["entry"]) * config.LOT_SIZE, True, self.day))
            if available < float(source["entry"]) * config.LOT_SIZE:
                self._log(ctx, "takeover_skipped", book=held_by, to=m["book"], why="replacement unaffordable after sale")
                return None, None
        closed = paper.close_trade(cb, ctx, px, f"TAKEOVER by {m['book']}", o)
        closed["takeover"] = m["book"]
        self._log(ctx, "takeover", book=held_by, to=m["book"], key=pos["key"], exit=px, pnl_rs=closed["pnl_rs"],
                  ret_pct=closed["ret_pct"])
        self._log(ctx, "exit", book=held_by, rule=pos.get("rule"), key=pos["key"], exit=px, reason=closed["reason"],
                  pnl_rs=closed["pnl_rs"], ret_pct=closed["ret_pct"], capital=cb.capital, **exit_fill(self.day, closed))
        self.reason = f"flat after the take-over of {held_by} by {m['book']}"
        return ("exit", closed), ok[0]

    def _handover(self, cb, books, ctx, fired, reg, own):
        """16 Nov (review). The account has promised itself to a FILLER whose entry has not filled yet, or fills on
        this very step, and a MAIN-family book fires an eligible trigger. Nothing has been bought, so nothing is sold:
        the filler's claim is dropped and the main-family trigger takes the account in this step. Before this the
        main family's trigger was logged "pending" and lost for good (a trigger is seen only on its own step), and the
        account sat in the filler's trade while the main family ran its own. Returns (member, pending entry) or None."""
        if (ctx.get("blackout") or {}).get("on"):
            return None
        ok = [(m, pe) for m, pe in fired if may_take_over(m) and m["book"] != own["book"]
              and self._check(m, pe, cb, books, ctx, reg) is None]
        if not ok:
            return None
        cb.ctl.pop("owner", None)
        self._log(ctx, "handover", book=own["book"], rule=own.get("rule"), key=own.get("key"), to=ok[0][0]["book"],
                  why="the filler's trade was not yet the account's: its claim goes to the main family")
        return ok[0]

    def _risk_exit(self, cb, books, ctx, held_by):
        """16 Nov (review). The engine has no futures and no index price (engine_main._risk_step, in a blackout). A
        council book (the main family, and every shadow book built as a strategy class) is stepped there and keeps its
        premium stop and its clock. An ordinary paper book, such as the live filler lvl_trail_re, is NOT stepped in
        that state, so a trade copied from it would sit with no stop at all. The account therefore leaves such a trade
        at the option's own quote as soon as that quote is fresh, whatever the member's tier. A trade copied from a
        council book is left to that book. Returns ("exit", trade) or None. The source book keeps its own position."""
        pos = cb.pos
        src = books.get(held_by)
        if src is None or src.p.get("council") or pos.get("unresolved"):
            return None
        px, o = self._sale_price(ctx, pos)
        # 24 Dec: one engine step without a price (every restart begins with one) sold a sound trade at once while its
        # book kept it. The state must now last RISK_WAIT_S. The trade's own premium stop still sells during the wait.
        now = ctx["now_s"]
        if getattr(self, "_risk_since", None) is None:                          # cleared by every step that has prices
            self._risk_since = now
        if px is None:
            return None
        stop = src.p.get("prem_hard_stop") or src.p.get("prem_stop") or 0.0
        if config.live_fixes(self.day) and now - self._risk_since < RISK_WAIT_S and not (stop and px <= pos["entry"] * (1.0 - stop / 100.0)):
            return None
        # the filler is not stepped in this state, so an exit of its own that was already waiting for its print cannot
        # fill here and must not pin the account for the whole outage (16 Nov, two verifiers)
        pos.pop("pending", None)
        closed = paper.close_trade(cb, ctx, px, "NO-UNDERLYING trade of a book that is not stepped: closed", o)
        self._log(ctx, "exit", book=held_by, rule=pos.get("rule"), key=pos["key"], exit=px, reason=closed["reason"],
                  pnl_rs=closed["pnl_rs"], ret_pct=closed["ret_pct"], capital=cb.capital, **exit_fill(self.day, closed))
        self.reason = f"flat: left {held_by}'s trade, no underlying price"
        return ("exit", closed)

    def _own_exit(self, cb, books, ctx, held_by):
        """An exit the ACCOUNT decides while the source book still holds. None here; AdaptiveConductor's summit policy
        has one (the 14:00 take). Returns ("exit", trade) or None; the source book keeps its own position."""
        return None

    def admit(self, m, pe, cb, books, ctx):
        """An account-level yes/no on a pool trigger: None admits it, a text refuses it (logged as rule_block). The live
        Conductor admits everything here (returns None); AdaptiveConductor (shadow accounts) overrides it."""
        if getattr(self, "policy", None) == "regime" or getattr(self, "regime_mode", False) or (self.name == BOOK and _since(self.day, "2026-11-21")):
            closed = [t for t in (getattr(cb, "trades", []) or getattr(cb, "closed", []) or []) if not t.get("adjustment")]
            now_s = ctx.get("now_s") if ctx else pe.get("t")
            return regime_admit(self.day, m, pe, closed=closed, now_s=now_s)
        return None

    def _fired(self, books, now):
        """Pool books whose trigger fired THIS step, in priority order: (entry, pending_entry)."""
        out = []
        for m in self.members:
            b = books.get(m["book"])
            if b is None:
                continue
            pe = b.ctl.get("pending_entry")
            if pe and pe.get("t") == now:
                out.append((m, pe))
            elif not pe and b.pos and b.pos.get("t_in") == now and b.pos.get("trigger_t") in (None, now):
                # a book filled on the trigger print itself (config.FILL_NEXT_PRINT off): treat the fill as the trigger
                p = b.pos
                out.append((m, {"t": now, "time": p.get("time_in"), "key": p["key"], "id": p.get("id"),
                                "why": p.get("why"), "weather_trig": p.get("weather_trig"), "filled": True}))
        return out

    def _await_fill(self, cb, books, ctx, own):
        src = books.get(own["book"])
        pe = src.ctl.get("pending_entry") if src is not None else None
        if pe and pe.get("t") == own["t"]:
            return None                                # still waiting for the first print
        spos = src.pos if src is not None else None
        if spos and (spos.get("trigger_t") == own["t"] or (spos.get("trigger_t") is None and spos.get("t_in") == own["t"])):
            cb.ctl.pop("owner", None)
            cb.ctl.pop("_restored_owner", None)
            pos = self._open(cb, spos, ctx, own)
            if pos is None:
                self._log(ctx, "unaffordable", book=own["book"], rule=own.get("rule"), key=own["key"], trigger=own["t"],
                          why=cb.blocked, capital=cb.capital)
                self.reason = f"flat: {cb.blocked}"
                return None
            self._log(ctx, "entry", book=own["book"], rule=own.get("rule"), key=pos["key"], trigger=own["t"], entry=pos["entry"],
                      lots=pos["lots"], why=pos.get("why"), fill_delay_s=pos.get("fill_delay_s"))
            self.reason = f"holding via {own['book']}"
            return ("entry", pos)
        cb.ctl.pop("owner", None)                      # lapsed or rejected: release at once
        restored = cb.ctl.pop("_restored_owner", None) is own
        why = ("restarted without the source's pending request" if restored else
               (src.blocked if src is not None else "") or "entry lapsed")
        self._log(ctx, "release", book=own["book"], rule=own.get("rule"), key=own["key"], trigger=own["t"], why=why)
        self.reason = f"flat: {own['book']} {why}"
        return None

    def _open(self, cb, spos, ctx, own):
        px = float(spos["entry"])
        from . import truefill
        true = truefill.active(self.day)
        quote = (ctx.get("by_key") or {}).get(spos["key"])
        if true:
            # 23 Dec (docs/179 F-01): the account's own all-in order at order-book prices, charges paid from its cash
            fill_why = []
            order = truefill.buy(ctx, quote, spos, cb.capital, self.day, fill_why)
            if order is None:
                cb.blocked = f"premium ₹{px:.1f} unaffordable"
                return None
            qty, fill_px, buy_fee, basis = order
            lots = qty // config.LOT_SIZE
        else:
            lots = config.all_in_lots(cb.capital, px)   # all-in on every trade (owner), the Conductor's own capital
            if lots < 1:
                cb.blocked = f"premium ₹{px:.1f} unaffordable"
                return None
            qty = lots * config.LOT_SIZE
        pos = _copy_position(spos)
        pos.pop("pending", None)
        pos.update({"lots": lots, "qty": qty, "slices": config.slices(qty, self.day),
                    "src": own["book"], "rule": own.get("rule"), "standing": own.get("standing"),
                    "tier": int(own.get("tier") or 1)})
        if true:
            # "entry" stays the source's price: every rule, stop and display that reads it is unchanged. Only the
            # account's quantity and its capital use the fill.
            pos.update({"fill_entry": fill_px, "true_fill": True, "fill_in": basis, "buy_fee": round(buy_fee, 2)})
            if basis != truefill.SWEEP:      # docs/181 section 2: a weaker basis carries its reason and the quote's age
                pos.update({"fill_in_why": "; ".join(fill_why) or None, "fill_in_age": (quote or {}).get("age")})
        # A separate same-size mark for the account, never copied at the source's size.
        from .summit_net import depth_mark
        pos["depth_buy"] = depth_mark(ctx, quote, pos, buy=True)
        if config.SUMMIT_LIVE_PARALLEL and self.name in config.live_books(self.day):
            from . import summit_net
            pos["funded"] = summit_net.buy(cb, ctx, quote, pos)
        cb.pos = pos
        if pos.get("episode") is not None:
            cb.fired_episodes.add(pos["episode"])
        return pos

    def _follow(self, cb, books, ctx):
        pos = cb.pos
        src = books.get(pos.get("src"))
        spos = src.pos if src is not None else None
        if spos and spos.get("t_in") == pos["t_in"] and spos.get("key") == pos["key"]:
            for k in ("last", "peak_pts", "best_prem", "peak_t", "worst_pts", "best", "trail", "best_spot", "peak_bid", "stale_exit", "rules",
                      "earned_floor_pct", "earned_floor_kind", "earned_floor_peak", "earned_floor_reason",
                      "gt_peak", "gt_peak_raw", "gt_peak_t", "lock_floor", "lock_armed", "lock_armed_at",
                      "stop_spot", "target_spot"):
                if k in spos:
                    pos[k] = spos[k]
            pos["pending"] = copy.deepcopy(spos["pending"]) if spos.get("pending") else None
            if pos["pending"] is None:
                pos.pop("pending", None)
            return None
        # the owner closed (or vanished): the Conductor closes on the same print
        t = None
        if src is not None:
            for x in reversed(src.trades):
                if x.get("t_in") == pos["t_in"] and x.get("key") == pos["key"]:
                    t = x
                    break
        o = (ctx.get("by_key") or {}).get(pos["key"])
        if t is None:
            # docs/34 F04: the source position is gone and no closed trade explains it (a restart lost the book, the
            # book was removed, ...). That is an integrity fault, not an exit. The account stays open, marked
            # unresolved, until a FRESH quote on its own contract exists; it then leaves at that quote as a
            # RECOVERY — an accounting adjustment, flagged on the trade and excluded from scoring — never at a
            # remembered price.
            fresh = o is not None and o.get("ltp") is not None and (o.get("age") or 0.0) <= config.EXIT_QUOTE_STALE_S
            if not pos.get("unresolved"):
                pos["unresolved"] = ctx.get("now_s")
                self._log(ctx, "integrity", book=pos.get("src"), key=pos["key"], t_in=pos["t_in"],
                          why="source position vanished with no closed trade", fresh_quote=fresh)
                self.reason = f"holding via {pos.get('src')} — UNRESOLVED: source position vanished"
            if not fresh:
                return None
            px, reason = float(o["ltp"]), "RECOVERY source lost, fresh quote"
            pos["stale_exit"] = False
        else:
            px, reason = float(t["exit"]), t["reason"]
            if t.get("t_out", ctx["now_s"]) != ctx["now_s"]:
                pos["late_source_exit"] = True
            for k in ("stale_exit", "exit_fill_delay_s", "exit_trigger_px", "exit_trigger_t"):
                if k in t:
                    pos[k] = t[k]
        pos.pop("pending", None)
        closed = paper.close_trade(cb, ctx, float(px), reason, o)
        if t is None:
            closed["adjustment"] = "recovery"          # not a trading fill: scoring leaves it out (conductor/score.py)
            self._log(ctx, "adjustment", book=pos.get("src"), key=pos["key"], exit=px, pnl_rs=closed["pnl_rs"],
                      capital=cb.capital, unresolved_s=round(ctx["now_s"] - (pos.get("unresolved") or ctx["now_s"]), 1))
        if t is not None:                              # the owner's own exit quote, not this step's
            closed["exit_bid"], closed["exit_ask"] = t.get("exit_bid"), t.get("exit_ask")
            closed["exit_quote_age"], closed["time_out"], closed["t_out"] = t.get("exit_quote_age"), t.get("time_out"), t.get("t_out")
            closed["hold_s"] = (t.get("t_out") or ctx["now_s"]) - pos["t_in"]
        self._log(ctx, "exit", book=pos.get("src"), rule=pos.get("rule"), key=pos["key"], exit=px, reason=reason,
                  pnl_rs=closed["pnl_rs"], ret_pct=closed["ret_pct"], capital=cb.capital,
                  **dict({k: closed.get(k) for k in EXIT_FILL_KEYS} if closed.get("true_fill") else {},
                         **exit_fill(self.day, closed)))
        self.reason = f"flat after {pos.get('src')} {reason}"
        return ("exit", closed)


# ── 13 Nov: shadow Conductors (docs/research/13nov master plan tier 2). Same pool, same priority, its own account. ──
# Never the champion; the live Conductor above is unchanged (admit() returns None there).
SIDE_TAPE_BOOKS = ("c20_8x", "c20_9x", "c20_9t", "c20_9v", "c20_9e", "c20_9h", "c20_9s", "c20_9y", "c20_9x_r002",
                   "c20_9x_r004", "fx_c20_9y", "fr_c20_9y", "rx_c20_9y")   # R20 E6: the c20 family's shadow trades
SIDE_N, SIDE_MIN = 12, 3
WHIPSAW_S = 900.0  # 15 min optimal quant cool-down (empirically derived: eliminates choppy loss cascades without killing recovery trades)
# 14 Nov (docs/57): policy "prexp" refuses nothing; its account pools the live pool PLUS the pre-expiry thrust books
# (lowest priority, this shadow account only; the pool file and the live Conductor are untouched).
EXTRA_POOL = {"prexp": ("thr_sis", "thr_hw"),
              "fade": ("fade20", "fade60", "orbfade")}   # 14 Nov night (docs/58): the champion's pool plus the three
#                                                        fades. One per-second account, 13 months, real classes: 708 trades,
#                                                        +1.4 % a trade, 9 of 13 months up, against 442, +1.4 %, 7 of 13 alone
#                                                        (the year before the recorded window: +749 against +257 points).
# 14 Nov night (docs/58): policy "fadeonly" REPLACES the pool for its own shadow account: the fade books and nothing
# else (four years: the fades alone +2.6 / +2.1 % a trade; pooled with the pullback pattern +0.9 / +0.4 %).
REGIME_NORMAL_BOOKS = ("t28_fwd", "t28_fill", "adv_expand")
REGIME_EXPIRY_BOOKS = ("c20_9y", "c20_9s", "c20_9v", "c20_9x", "c20_9t", "c20_8x", "adv_expand")
REGIME_V2_FROM = "2026-11-26"
REGIME_V2_NORMAL_BOOKS = ("apex_edge", "t28_dur20", "t28_fill")
REGIME_V2_EXPIRY_BOOKS = ("spot_orb45", "apex_edge")
REGIME_V3_FROM = "2026-11-27"
REGIME_V3_BOOKS = ("spot_orb45", "apex_edge")
# 1 Dec (owner: "My previous code which had c20_9y book running ... performed much better"; docs/121): c20_9y is back
# in the account beside the two V3 books, every session, from 2 Dec. On 1 Dec (expiry day) the account took one losing
# opening-range trade (-19.5 %) while c20_9y, running in shadow, made +132.8 % in 16 trades. Offline account on the
# books' own trades (research/winners/pools.py): the three together +1,933.7 against +535.7 for the V3 two on the 26
# replayed days, and +690.8 against +288.4 on the 17 live days on which all three existed. IN-SAMPLE; most of it is
# three expiry days; the worst day goes from -19.8 to -68.5. The c20 chop sieve is not applied (it cost in both sets).
REGIME_V4_FROM = "2026-12-02"
# 1 Dec evening (owner: "Yes, switch to ts"): the leader is ts_c20_9y, c20_9y's entries with two exit changes (expiry
# days: take profit at +60 %; other days: the 15-minute stall exit). research/winners/addbook.py, docs/121 section 10.
REGIME_V4_LEAD = "ts_c20_9y"
REGIME_V4_BOOKS = (REGIME_V4_LEAD, "spot_orb45", "apex_edge")
# 2 Dec evening (owner: "Yes, add it"): the noise-area breakout book (apex/engine/council/noise_brk.py) is the account's
# fourth book from 3 Dec. On 2 Dec the three books gave four signals and none before 10:00, after Nifty had fallen 184
# points; noise_brk, in shadow, bought a put at 09:21 and made +21.9 % in two trades. It is the one book that trades
# the first 45 minutes. Evidence: two years of real option bars, 372 sessions, 771 trades, +0.76 % a trade, both
# halves up (research/published/pub6.py); about zero on the 29 recorded days, where it slightly lowered the leader's
# account. It trades normal days only (its own rule), comes last in the order (lowest return per trade in pool.json)
# and so takes the account only while it is flat. The same-side rule is the leader's and does not cover it.
# Off: config.REGIME_NOISE_FROM = "9999-12-31".
REGIME_NOISE_BOOK = "noise_brk"
REGIME_NOISE_FROM = config.REGIME_NOISE_FROM


def v4_books(day):
    """the V4 account's books on a session day: the three, and noise_brk from REGIME_NOISE_FROM."""
    return REGIME_V4_BOOKS + ((REGIME_NOISE_BOOK,) if str(day) >= REGIME_NOISE_FROM else ())


def summit_books(day):
    """the books of the summit account (the live account until 23 Dec; conductor_y23 and the trial accounts after):
    the four, and from config.SUMMIT_FROM the filler too (16 Dec, review: a filler trade read as an outsider's)."""
    return v4_books(day) + ((summit.FILL,) if str(day) >= summit.FROM else ())


def account_books(day):
    """the books the LIVE account trades on a session day, for the screens that mark "one of the account's own books":
    from config.PAIR_FROM the pair (Pullback, Opening range); the summit account's books before it."""
    return tuple(config.PAIR_BOOKS) if config.pair_on(day) else summit_books(day)


# 23 Dec evening (owner: "change the live conductor"; docs/187, research/live23dec): the PAIR accounts. policy -> its
# books, in the same-step order (the first wins; never pool.json's return figures, where Opening range is ahead).
#   "pair" the live account from config.PAIR_FROM: Pullback then Opening range, no refusals, source-managed exits
#   "pf"   conductor_pf: the pair + the early profit floor (config.PAIR_FLOOR_ARM_PCT / PAIR_FLOOR_PCT)
#   "p4"   conductor_p4: the pair, then the Leader and the Breakout; a book rests after its own second losing trade
#   "pp"   conductor_pp: the pair, Opening-range trades managed on Pullback's premium plan
#   "pl"   conductor_pl: the pair, no Opening-range trade once Nifty is config.PAIR_LATE_PCT % from its open that way
#   "ee"   conductor_ee: 30 Dec (docs/245): the pair's first trade of an expiry session or its eve, held for +10 %
#   "e50"  conductor_e50: the same with a sale at half the price paid
#   "cp"   conductor_cp: 30 Dec (docs/246): the pair, sold by what the account's own day still needs (climb_goal)
PAIR_POLICIES = {"pair": tuple(config.PAIR_BOOKS), "pf": tuple(config.PAIR_BOOKS), "p4": tuple(config.PAIR_P4_BOOKS),
                 "pp": tuple(config.PAIR_BOOKS), "pl": tuple(config.PAIR_BOOKS),
                 "ee": tuple(config.PAIR_BOOKS), "e50": tuple(config.PAIR_BOOKS), "cp": tuple(config.PAIR_BOOKS)}
EVE_POLICIES = ("ee", "e50")                                  # one held trade on an expiry session or its eve
DEC31_POLICIES = EVE_POLICIES + ("cp",)                       # first day config.EVE_FROM
PAIR_PLAN_SRC, PAIR_PLAN_BOOK = "spot_orb45", "apex_edge"      # "pp": this book's trades, on that book's exit numbers
PAIR_LATE_SRC = "spot_orb45"                                  # "pl": the only book its rule reads
PAIR_NAMES = {b: _short_name(b) for b in ("apex_edge", "spot_orb45", "ts_c20_9y", "noise_brk")}     # words only


ONLY_POOL = {"fadeonly": ("fade20", "fade60"), "normal_duo": ("t28_fwd", "t28_fill"),
             "regime": ("t28_fwd", "t28_fill", "adv_expand")}
NORMAL_DUO_FROM = "2026-11-21"  # frozen after the 20 Nov review; shadow only (docs/69)
# 20 Nov (owner: "maximize profit, minimize loss"; docs/69 backtest): the regime-decoupled account.
# Normal sessions: t28_fwd + t28_fill (dual-book, tier 1, no forced takeover, source-owned exits).
# Expiry sessions: the live c20 breakout pool (the main family, as it already trades). The regime
# account does NOT use t28_fwd/t28_fill on expiry days: the c20 breakout's +331 % on 2 expiry sessions
# is proven. On the 15 taped sessions with trades: +659 % vs the live conductor's +272 %. Today's
# -31.55 % loss becomes +48.45 %. One losing day (2 Nov, -23 %) against 14 winning days.
REGIME_FROM = "2026-10-17"  # covers all taped paper sessions (Oct 17 onward) and live forward sessions
# 28 Nov (docs/117, owner: "run it tonight"): APEX_RULE_TODAY=1 makes a replay of an OLD tape trade under TODAY's
# account rule: the dated switches of the account (V2, V3, the 18 Nov fill and take-over behaviour, the 21 Nov
# admission) all read as "already in force". Unset (every live session, every test) nothing changes.
RULE_TODAY = os.environ.get("APEX_RULE_TODAY") == "1"
if RULE_TODAY:
    REGIME_V2_FROM = REGIME_V3_FROM = REGIME_V4_FROM = REGIME_FROM
    if REGIME_NOISE_FROM < "9999":
        REGIME_NOISE_FROM = REGIME_FROM


# 1 Dec (docs/119 section 4a, docs/120): two of regime_admit's entry refusals are OFF from config.REGIME_VETO_OFF_FROM:
# "extreme adverse vwap dispersion" and "ORB blowoff overextension" (config.REGIME_VETO_OFF). On the 26 replayed days
# they turned away 11 trades of which 8 won; the same replay without them made +535.7 against +460.0, the 17 days on
# which neither had fired being identical. In-sample and 11 trades: it shows the refusals had not earned their
# place, not that the trades are good. The falling-knife refusal stays (8 winners, 8 losers refused; not tested).
# A day before that date keeps the rule it was traded with, so an earlier day replays as it was.
# APEX_VETO_OFF (replays only) overrides for every day: "vwap,blowoff,knife" names what is off, "none" = nothing off.
_VETO_ENV = os.environ.get("APEX_VETO_OFF")
VETO_OFF = (frozenset(x.strip() for x in _VETO_ENV.split(",") if x.strip() and x.strip() != "none")
            if _VETO_ENV is not None else None)
VETO_OFF_FROM = REGIME_FROM if RULE_TODAY else config.REGIME_VETO_OFF_FROM
SAME_SIDE_FROM = REGIME_FROM if RULE_TODAY else config.REGIME_SAME_SIDE_FROM


def veto_off(day, name):
    """True when the named refusal of regime_admit is switched off for this session day."""
    if VETO_OFF is not None:
        return name in VETO_OFF
    return name in config.REGIME_VETO_OFF and str(day) >= VETO_OFF_FROM


def _since(day, start):
    """True when the session `day` is on or after a dated switch, or when the replay asks for today's rule."""
    return RULE_TODAY or str(day) >= start


def _finite_float(d, *keys):
    for k in keys:
        val = d.get(k)
        if val is not None:
            try:
                fv = float(val)
                if math.isfinite(fv):
                    return fv
            except (TypeError, ValueError):
                return None
    return None


def _is_expiry_session(day, trade):
    """True when the trade's contract expires on `day` (a 0-DTE session)."""
    expiry = _expiry_of(trade)
    try:
        return datetime.strptime(expiry, "%Y-%m-%d").date() == datetime.strptime(day, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return False


def regime_admit(day, m, trade, closed=None, now_s=None, enforce_circuit_breakers=False, lead=None, extra=()):
    """Regime-decoupled admission:
    - Through 2026-11-25: Expiry sessions (0-DTE) trade c20 pool + adv_expand; normal sessions trade t28 duo + adv_expand.
    - 2026-11-26 (REGIME_V2_FROM, C2): Expiry sessions trade spot_orb45 + apex_edge; normal sessions trade apex_edge + t28_dur20 + t28_fill.
    - From 2026-11-27 (REGIME_V3_FROM, C3): All sessions trade protected spot_orb45 (15% prem_hard_stop) + apex_edge only.
    - From 2026-12-02 (REGIME_V4_FROM): All sessions trade ts_c20_9y + spot_orb45 + apex_edge; no chop sieve on the leader.
    - From 2026-12-03 (REGIME_NOISE_FROM): noise_brk as well (v4_books).
    lead, extra (12 Dec, the shadow accounts of REGIME_SHADOW): another book in the leader's place, and books added to
    the V4 set. The live account passes neither.
    Unknown expiry or expired contracts fail closed."""
    lead = lead or REGIME_V4_LEAD
    if day < REGIME_FROM:
        return "regime: before its observation window"
    expiry = _expiry_of(trade)
    try:
        exp_date = datetime.strptime(expiry, "%Y-%m-%d").date()
        session_date = datetime.strptime(day, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return "regime: unknown contract expiry"
    if exp_date < session_date:
        return "regime: expired contract"
    is_expiry = (exp_date == session_date)
    book = m.get("book") if isinstance(m, dict) else str(m)
    v4 = str(day) >= REGIME_V4_FROM
    v3 = str(day) >= REGIME_V3_FROM
    v2 = str(day) >= REGIME_V2_FROM
    if v4:
        normal_books = expiry_books = tuple(lead if b == REGIME_V4_LEAD else b for b in v4_books(day)) + tuple(extra)
    elif v3:
        normal_books = REGIME_V3_BOOKS
        expiry_books = REGIME_V3_BOOKS
    else:
        normal_books = REGIME_V2_NORMAL_BOOKS if v2 else REGIME_NORMAL_BOOKS
        expiry_books = REGIME_V2_EXPIRY_BOOKS if v2 else REGIME_EXPIRY_BOOKS
    if is_expiry:
        if book not in expiry_books:
            return f"regime: expiry session trades {'/'.join(expiry_books) if v2 else 'c20 pool'} only"
    else:
        if book not in normal_books:
            return f"regime: normal session trades {'/'.join(normal_books) if v2 else 't28 duo'} only"

    # Pre-trade exhaustion/climax gates specifically for pullback books to prevent buying exhausted moves:
    if book in ("t28_fwd", "t28_fill", "t28_dur20"):
        w = trade.get("weather_trig") or {}
        if w:
            reg_ext = _finite_float(w, "regime_ext_pct")
            vwap_str = _finite_float(w, "vwap_stretch_share")
            if reg_ext is not None and vwap_str is not None and reg_ext > 82.0 and vwap_str > 0.82:
                return "regime: quant veto (extreme regime stretch exhaustion)"
            mv300 = _finite_float(w, "mv300")
            bar1 = _finite_float(w, "bar1_body")
            if mv300 is not None and bar1 is not None and mv300 > 28.0 and bar1 > 4.5:
                return "regime: quant veto (momentum climax exhaustion)"

    # Quantitative Directional Regime Gate (Consensus Pillar 1):
    # In severe adverse displacement (vwap_z < -2.0), reject counter-trend breakout triggers.
    # Note: weather._sg pre-multiplies raw displacement by d (+1 for CE, -1 for PE), so
    # negative vwap_z strictly represents adverse market displacement for both sides.
    w_trig = trade.get("weather_trig") or trade.get("weather") or {}
    if w_trig:
        vwap_z = _finite_float(w_trig, "vwap_z")
        side = _side_of(trade)
        if vwap_z is not None and vwap_z < -2.0 and not veto_off(day, "vwap"):
            return f"regime: quant veto (extreme adverse vwap dispersion: vwap_z {vwap_z:.2f} < -2.0 for {side})"
        if v3 and book == "spot_orb45" and vwap_z is not None and vwap_z > 3.5 and not veto_off(day, "blowoff"):
            return f"regime: quant veto (ORB blowoff overextension: vwap_z {vwap_z:.2f} > 3.50 for {side})"

    # 28 Nov owner: no clock-based ORB ban or arbitrary post-target trading pause.
    # Retain the existing entry-time adverse-move test; it is trade-aligned.
    if v3 and book == "apex_edge":
        sig_tr = trade.get("signal_trig") or trade.get("signal_in") or {}
        dom_z = _finite_float(sig_tr, "z")
        if dom_z is None and w_trig:
            dom_z = _finite_float(w_trig, "dom_z")
        if dom_z is not None and dom_z < -1.5 and not veto_off(day, "knife"):
            return f"regime: quant veto (falling knife: domino z {dom_z:.2f} < -1.50)"

    # Quantitative Kaufman Efficiency Ratio Regime Sieve:
    # In low-efficiency chop (ER60 < 0.08, including 0.0), reject breakout triggers
    # In high-efficiency runaway trends (ER60 > 0.20), reject pullback fade triggers (t28_fill)
    if w_trig:
        er_val = _finite_float(w_trig, "er60", "eff_ratio")
        if er_val is not None:
            if (book in ("c20_9y", "c20_9s", "c20_9v", "c20_9x", "c20_9t", "c20_8x", "adv_expand")
                    or (book == "spot_orb45" and str(day) < REGIME_V3_FROM)) and er_val < 0.08 and not v4:
                return f"regime: quant veto (chop noise sieve: ER60 {er_val:.3f} < 0.08 for breakout {book})"
            elif book in ("t28_fill", "t28_core_fill") and er_val > 0.20:
                return f"regime: quant veto (trend runaway sieve: ER60 {er_val:.3f} > 0.20 for pullback {book})"

    # Quantitative Account-Level Chop & Capital Defense Gates:
    # Strictly disabled by default on the main trading account per user mandate (no circuit breakers / pauses).
    if closed and enforce_circuit_breakers:
        cur_cap = closed[-1].get("capital_after")
        # Gate 4: Daily Max Drawdown Circuit Breaker (-20% of start capital)
        # Protects against runaway whipsaw regimes destroying compounded profits
        if cur_cap is not None and float(cur_cap) <= float(config.START_CAPITAL) * 0.80:
            return f"regime: quant veto (daily max drawdown circuit breaker: capital {float(cur_cap):.0f} <= -20%)"

        # Gate 4B: Daily Peak Profit Protection (lock in gains once capital doubles / surges)
        peak_cap = max(float(x.get("capital_after") or 0.0) for x in closed)
        if peak_cap >= config.START_CAPITAL * 1.50:
            floor_cap = config.START_CAPITAL * 1.25 if peak_cap < config.START_CAPITAL * 2.0 else config.START_CAPITAL * 1.60
            if cur_cap is not None and float(cur_cap) <= floor_cap:
                return f"regime: quant veto (daily peak profit lock: capital {float(cur_cap):.0f} <= floor {floor_cap:.0f})"

        trig_t = now_s if now_s is not None else float(trade.get("trigger_t") or trade.get("t_in") or 0.0)

        # Gate 5: Directional Whipsaw Pause (2 consecutive losses)
        # Pauses entries for 15 minutes to let oscillating range chop settle
        if len(closed) >= 2:
            a, b = closed[-2], closed[-1]
            if (a.get("pnl_rs") or 0) < 0 and (b.get("pnl_rs") or 0) < 0:
                t_out_b = float(b.get("t_out") or 0.0)
                if trig_t - t_out_b < 900.0:
                    left_m = int((900.0 - (trig_t - t_out_b)) // 60) + 1
                    tag = "dual-side losses" if _side_of(a) != _side_of(b) else "consecutive losses"
                    return f"regime: quant veto (whipsaw pause: {tag}, {left_m} min left)"

    # 1 Dec night (owner: "Apply it live"; docs/121 section 11, research/losers/loop1.py): after the LEADER's losing
    # trade the account does not take the leader's next entry on the same side; the side is free again once the
    # account has taken a leader trade on the other side (or a winning one). Not a pause: the other side, and the two
    # other books, trade on. Earlier year, never used to tune it: 48 expiry days -741 -> -31, 135 normal days +249 ->
    # +321, a third fewer losing trades. Off: config.REGIME_SAME_SIDE_FROM = "9999-12-31".
    if closed and book == lead and str(day) >= SAME_SIDE_FROM and not veto_off(day, "sameside"):
        mine = [x for x in closed if x.get("src") == lead]
        if mine and (mine[-1].get("pnl_rs") or 0) <= 0 and _side_of(mine[-1]) == _side_of(trade):
            return f"regime: same side after the leader's losing trade ({_side_of(trade)}; free after its next trade on the other side)"

    # 1 Dec (V4): the leader (c20_9y that day, ts_c20_9y since the evening) trades as itself. On 1 Dec the level-rejection gate below would have turned the book's
    # +132.8 % day into +16.5 % for the account; over the 17 live days it cost 52 points, on the replayed days it was
    # neutral (research/winners/pools.py). The two other books keep it.
    if closed and not (v4 and book == lead):
        trig_t = now_s if now_s is not None else float(trade.get("trigger_t") or trade.get("t_in") or 0.0)
        # Gate 6: Resistance Rejection / Price Level Memory (+/- 5.0 pts within 45 min)
        # Prevents re-entering the same side at a price level that was just rejected
        spot_now = float(trade.get("spot_in") or 0.0)
        if not spot_now:
            m_s = re.search(r"spot (\d+\.\d+)", str(trade.get("why") or ""))
            if m_s:
                spot_now = float(m_s.group(1))
        side_now = _side_of(trade)
        if spot_now > 0:
            for prev in reversed(closed):
                if trig_t - float(prev.get("t_out") or 0.0) > 2700.0:
                    break
                if (prev.get("pnl_rs") or 0) < 0 and _side_of(prev) == side_now:
                    prev_spot = float(prev.get("spot_in") or 0.0)
                    if not prev_spot:
                        m_prev = re.search(r"spot (\d+\.\d+)", str(prev.get("why") or ""))
                        if m_prev:
                            prev_spot = float(m_prev.group(1))
                    if prev_spot > 0 and abs(spot_now - prev_spot) <= 5.0:
                        return f"regime: quant veto (level rejection: {side_now} at {spot_now:.1f} within 5pts of failed trade at {prev_spot:.1f})"

    return None


def regime_block(day, trade):
    """Backward-compatible helper."""
    return regime_admit(day, {"book": "t28_fwd"}, trade)


def normal_duo_block(day, trade):
    """Normal-session shadow admission; unknown expiry fails closed."""
    if day < NORMAL_DUO_FROM:
        return "normal duo: before its forward observation window"
    expiry = _expiry_of(trade)
    try:
        exp_date = datetime.strptime(expiry, "%Y-%m-%d").date()
        session_date = datetime.strptime(day, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return "normal duo: unknown contract expiry"
    return None if exp_date > session_date else "normal duo: expiry session or expired contract"
# 15 Nov (owner: "Yes, build the shadow"; docs/60 section 7): policy "xswitch" keeps the live pool on normal days and
# on expiry days hands the account to ONE expiry style: the pool (the champion's breakout) when its last XS_N expiry
# days summed at least as much as fade3x's, otherwise fade3x alone. 83 research expiry days, causal prices: +1,186
# against the pool's -634 (t 4.23 on the daily difference; selected after the fact, so a shadow). The history is
# <LEARN_DIR>/expiry_switch.json, seeded from the research and extended each evening by apex/engine/learning.py.
XS_BOOK, XS_N = "fade3x", 6
# 15 Nov (owner: "Yes, start"; docs/63 section 6.2, docs/64): policy "rtfirst" keeps the live pool and puts ONE of its
# books first on a same-tick tie. All five pool books share the entry, so the live account's exits are those of whichever
# book wins the tie: c20_9y owned 18 of its 22 live trades, and the rent-trail book c20_9t (last in priority) owned 1.
# On 13 Nov 12:36 every pool book bought the same put; the account, copying c20_9y, lost 7.1 % on the forward trail and
# c20_9t's rent trail sold the same entry at +5.0 %. Four live days in rupees: c20_9t +64.6 %, c20_9y +1.7 %, the
# Conductor +43.7 %. A lead on four days, against an in-sample priority that ranks c20_9t last: a shadow account.
FIRST_BOOK = {"rtfirst": "c20_9t"}
# 16 Nov (docs/65): policy "v1" = the live account as it traded until 16 Nov (the five c20 books, no check at all), kept
# as a shadow account so every evening shows what the old pool would have done beside the new one. Its pool is the pool
# file AS IT STOOD on V1_DAY, whatever rows are added later.
V1_DAY = "2026-11-16"
# 16 Nov (docs/65): the guard accounts. Seven agents searched about 15,000 yes/no conditions on the photograph for one
# that marks the main family's losing entries; none can be told from the best of a chance search. The five that looked
# best run as SHADOW accounts: the live pool, with one more register rule on the main family (tier 1). Each evening
# shows what each guard would have done; one goes live only on a forward record. policy -> the rule it adds.
# g5 (R-027, the regime filter's confidence) was withdrawn the same evening, before any test day: its item depends on
# the second the engine starts, so a replay's verdict is not the live verdict (docs/65 section 2c).
GUARDS = {"g1": "R-023", "g2": "R-024", "g3": "R-025", "g4": "R-026"}
# 16 Nov (docs/65): the shadow FILLERS. Owner: "apply more books when the system is idle and check when they are
# profitable." Each account is the live pool plus one more tier-2 book behind its own register rule: it trades only
# while the main family is silent, hands the account over to a main-family trigger, and sits on the bench like the
# live filler. In-sample each of these is better on about as many days as it is worse, so none is live; a filler is
# promoted by one row in the pool file. policy -> (books, the rule each must pass).
SHADOW_FILLERS = {"f1": (("spot_dc12_t12",), "R-028"),     # quiet breakout retest, the contract's last two sessions
                  "f2": (("orbfade",), "R-029"),           # opening-range fade, account idle 30 minutes
                  "f3": (("t28_fill",), "R-022"),          # the live filler's sister with the normal-day retest, VWAP side
                  "f4": (("n02_ctl_mr",), "R-030"),        # the 30-second fade, only while range mode is on
                  "f5": (("p02_top1",), None),             # the forecast's top 1 % edge, every trigger
                  "f6": (("n02_relax",), "R-031"),         # the relaxation fade, only from 13:30
                  "f7": (("sq_expand",), None),            # NEW entry: a tight box broken with the day
                  "f8": (("rev_fbreak",), None)}           # NEW entry: the failed break of the day's extreme, normal days
# 16 Nov (docs/65): the same pool under another LEADER. policy -> (the live leader's book, the book that replaces it).
# "ts": ts_c20_9y, the leader with the +60 % take-profit on expiry days as well as the stall exit on normal days. Two
# agents recommended it as the live leader; it stays a shadow because the take-profit was fitted on the four recorded
# expiry days, has no forward day, and by construction gives up the largest winners (the owner's promotion standard
# asks a change to keep two thirds of the top trades). On a normal day this account equals the live one.
# "alt": the live pool under the OTHER of the two leaders (the stall-exit book st15_c20_9y and the plain-exit book
# c20_9y), whichever one is live: a year of normal days tested on 14 Nov did not favour the stall exit, the 13 recorded
# sessions do, so the one that is not live always runs beside the one that is (docs/65 section 2c).
ALT_LEADER = {"st15_c20_9y": "c20_9y", "c20_9y": "st15_c20_9y"}
LEADER_SWAP = {"ts": lambda lead: "ts_c20_9y", "alt": lambda lead: ALT_LEADER.get(lead)}
# 12 Dec (owner: "Yes, set them up"; docs/128, research/books12dec/suggest.py): two shadow accounts that are the LIVE
# account with one difference each, under the live account's own admission (regime_admit), so their record builds
# beside the real one on live fills. Neither trades the real account.
#   "cy": plain c20_9y in the leader's place (ts_c20_9y's entries, the plain exits). On the 36 counted days the two
#         are level; on the last 18 and on the 10 live days the plain exits made more. Ten live days: a lead.
#   "p1": the forecast book p02_top1 added as one more main-family book, last on a same-tick tie. On the counted days
#         it raised the plain-walk total on every split, with about twice the trades, and it is not known whether the
#         forecast model had already seen the replayed days.
# The older accounts conductor_alt and conductor_f5 do not answer these: they carry no admission rule, and since the
# V4 leader "alt" has no other leader to swap in.
# 13 Dec (owner: "Yes, add the shadow"; docs/132): "c9s" = the live account with c20_9s in the leader's place. The only
#         change of the ten-agent study that beat today's four on all 36 days, on the 10 live days and with charges;
#         in-sample (c20_9s made 3 Nov) and weaker on days 19-36. Judge it on new live days by the 7-test standard.
# 15 Dec (owner: "Yes, add shadow A"; docs/135): "cxe" = the leader's place by the kind of day. A contract that expires
#         today is the live leader's, as in the live account; on every other day the place is c20_9s's. Both books sit
#         in the pool and regime_admit turns away the one whose day it is not. In-sample on the 36 taped days (rule A of
#         docs/135: better than today's four on all 36 days, the last 18, the 10 live days and with charges; without
#         its best three days the lead is 1.07 times). Judge it on new live days by the 7-test standard.
# 15 Dec evening (owner: "Move all the others to shadow accounts"; docs/146): "four" = the live account as it traded
#         until 15 Dec, nothing changed (the live account itself is conductor_summit from config.SUMMIT_FROM).
REGIME_SHADOW = {"cy": {"lead": "c20_9y"}, "p1": {"extra": ("p02_top1",)}, "fl": {}, "c9s": {"lead": "c20_9s"},
                 "cxe": {"lead": "c20_9s", "live_lead_on_expiry": True}, "four": {}}
# 15 Dec evening (docs/142, 145, 146): the summit policies. "summit" = the live account from config.SUMMIT_FROM
# (live_conductor below); "alpha" = the shadow conductor_alpha. The pool's four books, then the filler spot_pb45 as
# one more main-family row (last on a same-tick tie, as in the study); the account's own admission with the filler
# let in; then apex/engine/summit.refuse. "summit" also sells a trade entered from 14:00 at the first +3 % from
# minute 5 (Conductor._own_exit).
SUMMIT_POLICIES = summit.POLICIES


def shadow_kw(spec, day, trade):
    """the lead= / extra= a REGIME_SHADOW account passes to regime_admit for this trade."""
    if spec.get("live_lead_on_expiry") and _is_expiry_session(day, trade):
        return {k: spec[k] for k in ("extra",) if k in spec}
    return {k: spec[k] for k in ("lead", "extra") if k in spec}
# 12 Dec (owner: "Yes, build both"; docs/129 section 6): "fl" = the live account with ONE more decision, the switch.
# While it holds a trade that is not the leader's, the held option can be sold UNDER its entry price, and the leader
# signals the OTHER side, it sells the held trade and takes the leader's (Conductor._takeover does the sale and the
# entry: the sale waits for the leader's own fill, needs a fresh quote, never in a blackout). On the 36 counted days
# this happened 4 times (21, 22 Oct, 26 Nov, 10 Dec): all four held trades were pullback trades that went on to lose
# about 10 %, sold at -1 to -3 % instead, and all four leader trades won; no trade that would have won was sold.
# Four cases, one of them carrying most of the gain: a shadow account. The offline twin (account_sim) does not
# switch: for this policy it gives the plain account.
FLIP_POLICY = "fl"


def flip_ok(pos, m, pe, px, lead=None):
    """The switch's own condition, in one place: the leader's trigger, on the other side from the held trade, the held
    trade not the leader's, and its sale price px under its entry. None of the four -> no switch."""
    lead = lead or REGIME_V4_LEAD
    if (m or {}).get("book") != lead or (pos or {}).get("src") == lead or px is None:
        return False
    a, b = _side_of(pos), _side_of(pe)
    return bool(a and b and a != b and float(px) < float(pos["entry"]))


# ── 16 Nov (docs/65): the bench ─────────────────────────────────────────────────────────────────────────────────────
# Owner: "Each book will work ... only when the past data suggests that they are profitable under a particular scenario."
# A FILLER (tier 2) stays in the account, for a kind of day, only while its own recent record on that kind of day is not
# negative. The scenarios are the two the data can carry today, an expiry day and a normal day: finer cells (by hour, by
# trend) were tested on the 13 sessions of 16 Nov and chose worse, because a cell then holds a handful of trades.
# The record is the filler's OWN trades (every trigger it took on its own paper account, not only those the account
# copied) INSIDE THE SCENARIO OF ITS OWN RULE (a trade whose trigger photograph the rule would have refused is not part
# of the record: the question is whether the book pays in the scenario it is admitted in), on its last BENCH_K
# sessions of today's kind BEFORE today. Under BENCH_N_MIN trades there is no verdict and the
# book stays in: it was admitted on research, and silence is not evidence against it. Benched = mean result not above
# zero, or not above zero without its single best trade. The main family (tier 1) is never benched.
BENCH_K = {False: 8, True: 4}          # sessions read: 8 normal days, 4 expiry days
BENCH_N_MIN = 5
BENCH_SEED = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "rules", "bench_seed.json")


def bench_path():
    """the fillers' live record, written each evening by learning.bench_record (read at call time: the test fence)."""
    return os.path.join(config.LEARN_DIR, "bench.json")


def filler_rules(pool=None):
    """{book: rule id or None} for every filler: the pool file's tier-2 books (the latest row of each) and the shadow
    fillers. One place, so the evening record, the seed and the report name the same books."""
    out = {}
    for e in (pool if pool is not None else load_pool()).get("entries") or []:
        if tier_of(e) == 2 and e.get("book"):
            out[e["book"]] = e.get("rule")
    for names, rid in SHADOW_FILLERS.values():
        for b in names:
            out.setdefault(b, rid)
    return out


def in_scenario(rid, w, reg=None):
    """1 / 0: does this trigger photograph pass the filler's rule `rid`? None when it cannot be told: no photograph, a
    rule that reads the account's own state (acct_ items are not in a book's photograph), or a rule that cannot be
    checked. No rule: every trade is in the scenario."""
    if not rid:
        return 1
    if not w:
        return None
    r = (reg if reg is not None else rules.register_rules()).get(rid)
    if r is None:                                       # the rule cannot be found (an unreadable register): cannot be told
        return None
    facs = [c.get("factor") for c in (r.get("allow_all") or [])] + [r.get("factor")] + [
        c.get("factor") for g in (r.get("block_any") or []) for c in g]
    if any(str(f).startswith("acct_") for f in facs if f):
        return None
    try:
        return 1 if rules.check_rule(rid, dict(w, **rules.derived(w)), {}, None, reg) is None else 0
    except Exception:
        return None


_BENCH_FILES = {}                      # path -> (mtime, parsed file): 22 accounts ask on the same trigger second


def _bench_file(path):
    """A bench file parsed once per change of the file ({} when it is missing or unreadable). Every account asks for
    its fillers' verdicts on the first filler trigger of the day; parsing the seed for each of them cost 10 ms apiece
    on one step (16 Nov). The live account's start-of-day lines read it first, so trading hours only stat it."""
    try:
        st = os.stat(path)
        mt = (st.st_mtime_ns, st.st_size)
    except OSError:
        return {}
    hit = _BENCH_FILES.get(path)
    if hit is None or hit[0] != mt:
        try:
            with open(path, encoding="utf-8") as fh:
                doc = json.load(fh)
        except (OSError, ValueError):
            doc = {}
        hit = _BENCH_FILES[path] = (mt, doc if isinstance(doc, dict) else {})
    return hit[1]


def bench_rows(book, seed_path=None, live_path=None):
    """[(day, expiry_day, ret_pct)] of the book's own trades: the research seed (apex/rules/bench_seed.json), then the
    live record; for a day present in both, the live record replaces the seed. A row may carry a fourth item, whether
    the trade was inside the scenario of the book's rule (in_scenario): rows marked 0 are left out."""
    by_day = {}
    for p in (seed_path or BENCH_SEED, live_path or bench_path()):
        rows = (_bench_file(p).get("books") or {}).get(book) or []
        fresh = {}
        for r in rows:
            try:
                fresh.setdefault(str(r[0]), [])                       # the day is known even when no trade qualifies
                if len(r) > 3 and r[3] is not None and not r[3]:
                    continue                                          # outside its rule's scenario: not its record
                fresh[str(r[0])].append((str(r[0]), bool(r[1]), float(r[2])))
            except (TypeError, ValueError, IndexError):
                continue
        by_day.update(fresh)
    return [x for d in sorted(by_day) for x in by_day[d]]


def bench_verdict(book, day, expiry, rows=None):
    """(allowed, text) for a filler on `day`, from its own trades on earlier days of the same kind (see BENCH above)."""
    rows = bench_rows(book) if rows is None else rows
    expiry = bool(expiry)
    kind = "expiry" if expiry else "normal"
    days = sorted({d for d, e, _r in rows if e == expiry and d < day})[-BENCH_K[expiry]:]
    r = [x for d, e, x in rows if e == expiry and d in days]
    if len(r) < BENCH_N_MIN:
        return True, f"{book}: {len(r)} trade(s) on its last {len(days)} {kind} session(s): too few to bench"
    mean, wo = sum(r) / len(r), sum(r) - max(r)
    ok = mean > 0 and wo > 0
    return ok, (f"{book}: last {len(days)} {kind} sessions, {len(r)} trades, mean {mean:+.1f} %, {wo:+.0f} % without its best"
                + ("" if ok else ": BENCHED on " + kind + " days until its record recovers"))


def xs_path():
    """the switch's history file, read at call time so the test fence (tests/conftest.py) redirects it."""
    return os.path.join(config.LEARN_DIR, "expiry_switch.json")


def _expiry_of(e):
    """the option's expiry date: the entry's own field, else the key NIFTY|OPT|<expiry>|<strike>|<side>."""
    x = e.get("expiry")
    if x:
        return str(x)
    parts = str(e.get("key") or "").split("|")
    return parts[2] if len(parts) >= 5 else ""


def xswitch_mode(day, path=None, n=XS_N):
    """("pool" | "fade", why) for expiry day `day`, from the expiry days BEFORE it. Under n days of history: the pool."""
    try:
        with open(path or xs_path(), encoding="utf-8") as fh:
            H = json.load(fh)
    except Exception:
        H = {}
    rows = [H[d] for d in sorted(H) if d < day and isinstance(H[d], dict)
            and H[d].get("champ") is not None and H[d].get("fade") is not None][-n:]
    if len(rows) < n:
        return "pool", f"expiry switch: {len(rows)} of {n} expiry days of history, the pool trades"
    c = sum(float(r["champ"]) for r in rows)
    f = sum(float(r["fade"]) for r in rows)
    if c >= f:
        return "pool", f"expiry switch: last {n} expiry days pool {c:+.0f} % >= {XS_BOOK} {f:+.0f} %"
    return "fade", f"expiry switch: last {n} expiry days {XS_BOOK} {f:+.0f} % > pool {c:+.0f} %"


def _side_of(t):
    return t.get("rr") or str(t.get("key") or "").rsplit("|", 1)[-1]


def shadow_members(policy, members, order, day, name):
    """The pool of a shadow account: the live members (already in priority order), replaced (ONLY_POOL) or followed
    by the account's own extra books (xswitch's expiry book, EXTRA_POOL). 15 Nov (review): one place, so the engine
    account (AdaptiveConductor) and the offline one (apex/conductor/account_sim.simulate) pool the same books."""
    def row(b, doc):
        # 16 Nov (review): a shadow account's own extra books are FILLERS (tier 2). With no tier they read as main
        # family, took the account over from the live filler, and the engine's list and the twin's sort put them on
        # different sides of it. As fillers they trade while the account is flat, hand over to the main family, and
        # come after the pool's own filler in both paths.
        # "bench": False: these accounts are "the pool plus this book, every trigger"; the bench (a record for a
        # filler admitted behind a rule) is not part of their definition, and no record is kept for most of them.
        return {"book": b, "rule": None, "standing": "low", "ret_per_trade": 0.0, "from": day, "shadow": True, "tier": 2,
                "bench": False, "note": f"{name}: {doc}"}
    ms = list(members)
    if policy in PAIR_POLICIES:                         # 23 Dec: the listed books in the listed order, nothing else
        if not config.pair_on(day) or (policy in DEC31_POLICIES and not config.eve_on(day)):
            return []                                   # an earlier day: these accounts did not exist, they never trade
        out = []
        for b in PAIR_POLICIES[policy]:
            if b not in order:
                continue
            base = next((m for m in ms if m.get("book") == b), None) or {}
            out.append({"book": b, "rule": None, "standing": "full", "tier": 1, "bench": False, "from": config.PAIR_FROM,
                        "ret_per_trade": base.get("ret_per_trade", 0.0), "ret_basis": base.get("ret_basis"),
                        "note": f"{name}: the pair account's book {len(out) + 1} of its order, no rule (docs/187)"})
        return out
    if policy == "regime":
        if day < REGIME_FROM:
            return []
        # On expiry days the regime account uses the live c20 pool (ms, the main family).
        # On normal days it uses t28_fwd + t28_fill as tier-1 members.
        # The day's session type is determined dynamically in admit(), but shadow_members must
        # provide BOTH sets so both books are running: the c20 books for expiry triggers and the
        # t28 books for normal triggers. The admit() callback enforces which fires.
        existing = {m.get("book") for m in ms}
        if str(day) >= REGIME_V4_FROM:
            regime_pool = v4_books(day)
        elif str(day) >= REGIME_V3_FROM:
            regime_pool = REGIME_V3_BOOKS
        elif str(day) >= REGIME_V2_FROM:
            regime_pool = tuple(dict.fromkeys(REGIME_V2_EXPIRY_BOOKS + REGIME_V2_NORMAL_BOOKS))
        elif day < "2026-11-22":
            regime_pool = ("t28_fwd", "t28_fill")
        else:
            regime_pool = ONLY_POOL["regime"]
        nd_books = [dict(row(b, "regime normal-session member (docs/69 backtest)"), tier=1)
                    for b in regime_pool if b in order and b not in existing]
        return [m for m in ms if tier_of(m) == 1] + nd_books + [m for m in ms if tier_of(m) == 2]
    if policy == "normal_duo":
        if day < NORMAL_DUO_FROM:
            return []
        return [dict(row(b, "normal-session dual-book experiment (docs/69)"), tier=1)
                for b in ONLY_POOL[policy] if b in order]
    if policy == "candidate":
        proposed = dict(load_pool(), activation_decisions=[])
        return sorted(active_entries(proposed, day, "2026-11-17"), key=lambda e: priority_key(e, order))
    if policy == "v1":
        return sorted(active_entries(load_pool(), V1_DAY, ""), key=lambda e: priority_key(e, order))
    if policy == "main":                                # 16 Nov (docs/65): the live pool's main family alone, no fillers
        return [m for m in ms if tier_of(m) == 1]
    if policy in SUMMIT_POLICIES:                       # 15 Dec: the pool's main family, then the filler as one more row
        main = [m for m in ms if tier_of(m) == 1]
        more = [dict(row(summit.FILL, "the filler: only within 60 min after a losing Leader trade on that side (docs/141)"), tier=1)] \
            if summit.FILL in order and all(m.get("book") != summit.FILL for m in main) else []
        return main + more
    if policy in REGIME_SHADOW:                         # 12 Dec: the live pool, another leader or one more main-family book
        spec = REGIME_SHADOW[policy]
        new = spec.get("lead")
        if new and new in order and spec.get("live_lead_on_expiry"):      # 15 Dec: both leaders, the twin right after
            out = []
            for m in (m for m in ms if m.get("book") != new):
                out.append(m)
                if m.get("book") == REGIME_V4_LEAD:
                    out.append(dict(m, book=new, note=f"{name}: {new} takes the leader's place on days that are not expiry days (docs/135)"))
            ms = out
        elif new and new in order:
            ms = [dict(m, book=new, note=f"{name}: {new} in the place of {REGIME_V4_LEAD} (docs/128)") if m.get("book") == REGIME_V4_LEAD else m
                  for m in ms if m.get("book") != new]
        more = [dict(row(b, "one more main-family book (docs/128)"), tier=1) for b in spec.get("extra", ())
                if b in order and all(m.get("book") != b for m in ms)]
        return [m for m in ms if tier_of(m) == 1] + more + [m for m in ms if tier_of(m) == 2]
    if policy in LEADER_SWAP:                           # 16 Nov: the live pool with another book in the leader's row
        old = next((m.get("book") for m in ms if tier_of(m) == 1), None)        # the live leader: the first main-family row
        new = LEADER_SWAP[policy](old)
        if old is None or new is None or new == old or new not in order:
            return ms
        return [dict(m, book=new, note=f"{name}: {new} in the place of {old} (docs/65)") if m.get("book") == old else m
                for m in ms if m.get("book") != new]                             # never the same book in two rows
    if policy in SHADOW_FILLERS:                        # 16 Nov: the live pool, then one more filler behind its rule
        names, rid = SHADOW_FILLERS[policy]
        return ms + [dict(row(b, f"shadow filler behind {rid or 'no rule'} (docs/65)"), rule=rid, tier=2, bench=True)
                     for b in names if b in order and all(m.get("book") != b for m in ms)]
    if policy in FIRST_BOOK:                            # the same pool, one book first (its standing "full" in this
        # 16 Nov (review): the book's row whatever its rule. From 17 Nov c20_9t sits behind R-021, and matching only
        # a row with no rule had turned this account into a copy of the live one. Its own pool rule stays on the row.
        hit = [m for m in ms if m.get("book") == FIRST_BOOK[policy]]
        if hit:
            first = dict(hit[0], standing="full", note=f"{name}: first on a same-tick tie (docs/64)")
            ms = [first] + [m for m in ms if m is not hit[0]]
    if policy in ONLY_POOL:
        ms = [row(b, "shadow pool only (docs/58)") for b in ONLY_POOL[policy] if b in order]
    if policy == "xswitch" and XS_BOOK in order and all(m.get("book") != XS_BOOK for m in ms):
        ms.append(row(XS_BOOK, "expiry days in fade mode only (docs/60)"))
    for b in EXTRA_POOL.get(policy, ()):                # after the sort: the extra books come last on a same-tick tie
        if b in order and all(m.get("book") != b for m in ms):
            ms.append(row(b, "shadow pool only (docs/57)"))
    # 16 Nov (docs/65): the live pool now ends with its fillers (tier 2). A shadow account's own extra books are
    # main-family members (tier 1): they come after the pool's main family and BEFORE the fillers, which is where
    # priority_key puts them, so the engine's list order and the offline twin's sort agree on a same-tick tie.
    return [m for m in ms if tier_of(m) == 1] + [m for m in ms if tier_of(m) == 2]


class AdaptiveConductor(Conductor):
    """policy "sidelock" (R20 E6, conductor_sl): refuse a trigger on side s when today's last SIDE_N closed c20-family
    trades on s number at least SIDE_MIN and losses exceed wins. It lifts by itself when wins catch up.
    policy "whipsaw" (R17, conductor_wp60): after the account's last two closed trades both lost and were on opposite
    sides, refuse every trigger for WHIPSAW_S after the last exit."""

    def __init__(self, day, book_order, policy, name, **kw):
        super().__init__(day, book_order, name=name, **kw)
        if policy not in ("sidelock", "whipsaw", "prexp", "fade", "fadeonly", "normal_duo", "regime", "xswitch", "rtfirst", "v1", "main", "candidate", "avwap") + tuple(GUARDS) + tuple(SHADOW_FILLERS) \
                + tuple(LEADER_SWAP) + tuple(REGIME_SHADOW) + tuple(SUMMIT_POLICIES) + tuple(PAIR_POLICIES):
            raise ValueError(f"unknown shadow Conductor policy {policy!r}")
        if policy in PAIR_POLICIES and not isinstance(self, PairConductor):
            raise ValueError(f"policy {policy!r} is a PairConductor's")     # this class would apply its own rules to it
        self.policy = policy
        self.members = shadow_members(policy, self.members, self.order, day, name)
        if policy in ("v1", "normal_duo", "regime"):     # independent frozen shadow, no inherited live-pool guards
            self.guards = []
        elif policy == "candidate":
            self.guards = active_guards(dict(self.pool, activation_decisions=[]), day, "2026-11-17")
        self.reason = "flat: no eligible trigger" if self.members else "pool empty"
        self.xs_mode = None                             # decided at the day's first expiry trigger
        self._ptr = {}                                  # book -> trades already read (O(new trades) a step)
        self._tape = {"CE": collections.deque(maxlen=SIDE_N), "PE": collections.deque(maxlen=SIDE_N)}

    def describe(self):
        if self.policy == "regime":
            return ["REGIME-DECOUPLED account: c20 breakout on expiry days, t28_fwd + t28_fill on normal days. "
                    "One all-in position, source-owned exits, no forced takeover."]
        if self.policy in SUMMIT_POLICIES:
            out = summit.describe(self.policy, self.day)
            if summit.FILL not in self.order:
                out.append(f"SUMMIT: the filler {summit.FILL} is not a book of this engine; the account trades without it")
            try:
                n = len(summit.prev_ranges(summit.folder(), self.day))
            except Exception:
                n = 0
            if n < summit.P["quiet_days"]:
                out.append(f"SUMMIT: only {n} earlier day range(s) on file ({os.path.join(summit.folder(), 'ranges.json')}); "
                           + ("the quiet-start rule is OFF today" if n == 0 else "the quiet-start rule uses those"))
            return out
        if self.policy == "normal_duo":
            return ["SHADOW normal-session experiment: t28_fwd then t28_fill on a same-step tie; "
                    "one all-in position, source-owned exits, no forced takeover. "
                    f"Forward window from {NORMAL_DUO_FROM}; expiry sessions refused. Not the active champion."]
        return super().describe()

    def _read_tape(self, books):
        new = []                                        # 14 Nov (review): all books' new trades, then ONE time order,
        for name in SIDE_TAPE_BOOKS:                    # so the tape holds the latest SIDE_N trades as offline_admit does
            b = books.get(name)
            if b is None:
                continue
            k = self._ptr.get(name, 0)
            ts = b.trades
            if k > len(ts):                             # a new day or a reload: start again
                k = 0
            new += [t for t in ts[k:] if not t.get("adjustment")]
            self._ptr[name] = len(ts)
        for t in sorted(new, key=lambda t: t.get("t_out") or 0.0):
            sd = _side_of(t)
            if sd in self._tape:
                self._tape[sd].append(1 if (t.get("pnl_rs") or 0.0) > 0 else 0)

    def _own_exit(self, cb, books, ctx, held_by):
        """15 Dec (docs/145 rule 14, agent 4's "late take"): the summit account sells a trade it ENTERED from 14:00,
        from minute 5, the first time the option's bid is 3 % or more over the entry. Only on a fresh quote; never in
        a blackout, on an unresolved position or while the source's own exit is already waiting for its print."""
        if "late_take" not in summit.exit_rules_for(self.policy, self.day):
            return None
        pos = cb.pos
        if not pos or pos.get("pending") or pos.get("unresolved") or (ctx.get("blackout") or {}).get("on"):
            return None
        try:                                            # a reading that cannot be taken is "not now", never a fault
            now = ctx.get("now_s")
            o = (ctx.get("by_key") or {}).get(pos["key"])
            if now is None or o is None or o.get("age") is None or float(o["age"]) > config.EXIT_QUOTE_STALE_S:
                return None
            bid, ask = float(o.get("bid") or 0.0), float(o.get("ask") or 0.0)
            if not 0 < bid <= ask < float("inf") or o["age"] < 0:                   # a torn quote (a bid over the ask) is not a price to sell at
                return None
            # Test the upper bound before touching the ladder. The sweep
            # still has to clear the same limit. Allow its top alignment tolerance.
            if not summit.take_now(pos["t_in"], pos["entry"], now, bid + .011):
                return None
            from .summit_entry import visible_bid
            bid = visible_bid(ctx, o, pos["qty"])
            if bid is None or not summit.take_now(pos["t_in"], pos["entry"], now, bid):
                return None
        except (TypeError, ValueError, KeyError):
            return None
        pos["exit_basis"] = "visible_bid_vwap"
        closed = paper.close_trade(cb, ctx, bid, "SUMMIT take: +3 % from minute 5 on a trade entered from 14:00", o)
        closed["summit_take"] = True
        self._log(ctx, "exit", book=held_by, rule=pos.get("rule"), key=pos["key"], exit=bid, reason=closed["reason"],
                  pnl_rs=closed["pnl_rs"], ret_pct=closed["ret_pct"], capital=cb.capital, **exit_fill(self.day, closed))
        self.reason = f"flat after the summit take on {held_by}'s trade"
        return ("exit", closed)

    def _summit_admit(self, m, pe, cb, books, ctx):
        """the account's own admission with the filler let in, then the summit rules (apex/engine/summit.py). A check
        that cannot be run refuses ITS trigger and says so; it never stops the step."""
        ts = [t for t in cb.trades if not t.get("adjustment")]
        now = ctx.get("now_s") if ctx.get("now_s") is not None else pe.get("t")
        cand = pe
        # 17 Dec (docs/147): a waiting signal carries no index level, so the level-rejection check in regime_admit
        # reached only the Opening-range book (its reason text names the level). From config.SUMMIT_LEVEL_ALL_FROM
        # the live account hands it the index level of this step, so the check works for every book, as studied.
        if self.policy == "summit" and str(self.day) >= str(getattr(config, "SUMMIT_LEVEL_ALL_FROM", "9999-12-31")) \
                and not pe.get("spot_in"):
            try:
                sp = float(ctx.get("spot") or 0.0)
            except (TypeError, ValueError):
                sp = 0.0
            if sp > 0.0 and sp == sp:
                cand = dict(pe, spot_in=sp)
        no = regime_admit(self.day, m, cand, closed=ts, now_s=now, extra=(summit.FILL,))
        if no is not None:
            return no
        facts = {}
        try:
            key = pe.get("key")
            strike = ((ctx.get("by_key") or {}).get(key) or {}).get("strike")
            if strike is None:
                strike = str(key).split("|")[3]
            env = summit.LiveEnv(ctx, books, key, self.day)
            no = summit.refuse(m.get("book"), _side_of(pe), strike, now, ts, env, summit.rules_for(self.policy, self.day), facts)
            if "iv" in facts:
                facts["iv_src"] = getattr(env, "iv_src", None)
        except Exception as e:
            no = f"summit: the check could not be run ({type(e).__name__}: {str(e)[:80]}): refused"
        self._log(ctx, "summit", book=m.get("book"), key=pe.get("key"), side=_side_of(pe), took=no is None, why=no, **facts)
        return no

    def admit(self, m, pe, cb, books, ctx):
        if self.policy in SUMMIT_POLICIES:
            return self._summit_admit(m, pe, cb, books, ctx)
        if self.policy == "regime":
            ts = [t for t in cb.trades if not t.get("adjustment")]
            return regime_admit(self.day, m, pe, closed=ts, now_s=ctx.get("now_s"))
        if self.policy == "normal_duo":
            return normal_duo_block(self.day, pe)
        if self.policy in REGIME_SHADOW:                            # 12 Dec: the live account's admission, one difference
            ts = [t for t in cb.trades if not t.get("adjustment")]
            return regime_admit(self.day, m, pe, closed=ts, now_s=ctx.get("now_s"), **shadow_kw(REGIME_SHADOW[self.policy], self.day, pe))
        if self.policy == "avwap":                                  # 5 Dec: the live account's own admission, then the
            ts = [t for t in cb.trades if not t.get("adjustment")]  # leader only beside the five-day AVWAP
            no = regime_admit(self.day, m, pe, closed=ts, now_s=ctx.get("now_s"))
            if no is not None or m.get("book") != AVWAP_LEADER:
                return no
            live = ctx.get("avwap")
            lv = live.read(ctx.get("now_s")) if live is not None and ctx.get("now_s") is not None else None
            no = avwap.refusal(lv, _side_of(pe), self.day)
            self._log(ctx, "avwap", book=m.get("book"), key=pe.get("key"), side=_side_of(pe), gap=avwap.gap(lv, _side_of(pe)),
                      hi=(lv or {}).get("hi"), lo=(lv or {}).get("lo"), px=(lv or {}).get("px"), took=no is None)
            return no
        if self.policy in EXTRA_POOL or self.policy in ONLY_POOL or self.policy in FIRST_BOOK or self.policy in ("v1", "main", "candidate") \
                or self.policy in SHADOW_FILLERS or self.policy in LEADER_SWAP:   # a filler's own rule is on its pool row
            return None
        if self.policy in GUARDS:                                   # one more rule on the main family, shadow only
            if tier_of(m) != 1:
                return None
            w = dict(pe.get("weather_trig") or {}, **rules.derived(pe.get("weather_trig")))
            return rules.check_rule(GUARDS[self.policy], w, ctx, None)
        if self.policy == "xswitch":
            if _expiry_of(pe) != self.day:                          # a normal day: the pool, as live
                return None if m.get("book") != XS_BOOK else f"expiry switch: {XS_BOOK} trades expiry days only"
            if self.xs_mode is None:
                self.xs_mode, why = xswitch_mode(self.day)
                self._log(ctx, "xswitch", mode=self.xs_mode, why=why)
            if (m.get("book") == XS_BOOK) != (self.xs_mode == "fade"):
                return f"expiry switch: {self.xs_mode} mode today"
            return None
        if self.policy == "sidelock":
            self._read_tape(books)
            sd = str(pe.get("key") or "").rsplit("|", 1)[-1]
            tp = self._tape.get(sd)
            if tp is not None and len(tp) >= SIDE_MIN:
                won = sum(tp)
                lost = len(tp) - won
                if lost > won:
                    return f"side lock: c20 {sd} today {won} won, {lost} lost (last {len(tp)})"
            return None
        ts = [t for t in cb.trades if not t.get("adjustment")]
        if len(ts) >= 2:
            a, b = ts[-2], ts[-1]
            if (a.get("pnl_rs") or 0) < 0 and (b.get("pnl_rs") or 0) < 0 and _side_of(a) != _side_of(b):
                left = WHIPSAW_S - ((ctx.get("now_s") or 0.0) - (b.get("t_out") or 0.0))
                if left > 0:
                    return f"whipsaw pause: two losses on opposite sides, {int(left // 60)} min left"
        return None


class PairConductor(AdaptiveConductor):
    """23 Dec evening (owner: "change the live conductor"; docs/187, research/live23dec). A PLAIN FOLLOWER: the
    account takes the first signal of its books while it is flat, in the listed order on a same-step tie, and leaves
    when the source book's own trade leaves. It refuses nothing: no at-the-money line, no bench, no register rule, no
    guard, no account admission, no entry model, no account exit of its own. What stays is the mechanics every
    account has: one position at a time, the wait for the source's own fill, no entry in a data blackout, the
    order-book purchase the cash can pay for (truefill.buy).
    policy "pair" = the live account from config.PAIR_FROM. The shadows differ in ONE thing each:
      "pf"  sells when the option's best price has been config.PAIR_FLOOR_ARM_PCT % over the entry and the bid for
            the whole position is back at config.PAIR_FLOOR_PCT % over it or less;
      "p4"  also takes the Leader's and the Breakout's signals (after the pair), and a book gives it no further trade
            that day once config.PAIR_P4_MAX_LOSSES of the account's trades from that book have lost;
      "pp"  manages an Opening-range trade itself on Pullback's premium numbers (target, stop, hold clock);
      "pl"  leaves an Opening-range signal alone when Nifty is already config.PAIR_LATE_PCT % or more from its open in
            the trade's direction (24 Dec, docs/189). With no reading of the open or of Nifty it takes the trade.
      "ee" and "e50" (30 Dec, docs/245) are not followers after the purchase: the day's first trade of the pair, only on
            an expiry session or the session before it, held past the source book's own exit until the whole position
            returns config.EVE_TARGET_PCT % after charges ("e50": or falls to config.EVE_STOP_PCT % under the price
            paid), and sold by config.EXPIRY_FLATTEN at the latest;
      "cp"  (30 Dec, docs/246) buys and follows as the pair does, and also sells by itself at climb_goal's target, fixed at
            the purchase, or at config.CLIMB_STOP_PCT % under the price paid, whichever comes before the source's exit.
    Before config.PAIR_FROM these accounts have no books and never trade."""

    def __init__(self, day, book_order, policy, name, **kw):
        if policy not in PAIR_POLICIES:
            raise ValueError(f"unknown pair policy {policy!r}")
        super().__init__(day, book_order, policy, name, **kw)
        self.guards = []                                # the pool file's guards are the summit account's, not this one's
        self.regime_mode = False

    def describe(self):
        if not self.members:
            since = config.EVE_FROM if self.policy in DEC31_POLICIES else config.PAIR_FROM
            return [f"PAIR account {self.name}: no books before {since}; it does not trade today"]
        if self.policy in EVE_POLICIES:
            stop = f", or at -{config.EVE_STOP_PCT:g} % on the price paid" if self.policy == "e50" else ", no stop"
            return [f"EVE account {self.name}: the first Pullback or Opening range trade of an expiry session or its eve, "
                    f"sold at +{config.EVE_TARGET_PCT:g} % after charges{stop}, out by %02d:%02d; one trade a day (docs/245)"
                    % config.EXPIRY_FLATTEN]
        ranks = ("first", "second", "third", "fourth")
        books = ", ".join(f"{PAIR_NAMES.get(m['book'], m['book'])} ({m['book']}) {ranks[i] if i < len(ranks) else i + 1}"
                          for i, m in enumerate(self.members))
        out = [f"PAIR: {books}; no refusals; each trade leaves with its source book (docs/187, research/live23dec)"]
        missing = [b for b in PAIR_POLICIES[self.policy] if b not in self.order]
        if missing:
            out.append("PAIR: NOT A BOOK OF THIS ENGINE: " + ", ".join(missing) + "; the account trades without it")
        if self.policy == "pf":
            out.append(f"PAIR floor: sells at +{config.PAIR_FLOOR_PCT:g} % once the option has been +{config.PAIR_FLOOR_ARM_PCT:g} %")
        elif self.policy == "p4":
            out.append(f"PAIR rest: a book gives no more trades today after {config.PAIR_P4_MAX_LOSSES} losing account trades of its own")
        elif self.policy == "pp":
            out.append(f"PAIR plan: {PAIR_PLAN_SRC} trades are managed on {PAIR_PLAN_BOOK}'s premium target, stop and hold clock")
        elif self.policy == "cp":
            out.append(f"PAIR climb: day at +{config.CLIMB_GOOD_DAY_PCT:g} % sells at +{config.CLIMB_PROTECT_PCT:g} %; day below zero sells once it is "
                       f"back at +{config.CLIMB_BACK_PCT:g} %; stop -{config.CLIMB_STOP_PCT:g} % on the price paid (docs/246)")
        elif self.policy == "pl":
            out.append(f"PAIR late: no {PAIR_LATE_SRC} trade once Nifty is {config.PAIR_LATE_PCT:g} % or more from its open that way")
        return out

    def step(self, cb, books, ctx):
        """"pf": the step on which the floor arms is reported as a change, so the engine saves the books at once. The
        best price is otherwise saved up to 20 s later, and a restart in between would forget that the floor was
        armed. Once a trade; it decides nothing."""
        res = super().step(cb, books, ctx)
        if self.policy == "pf" and res is None and cb.pos and not cb.pos.get("pair_floor_armed"):
            best, entry = cb.pos.get("best_prem"), cb.pos.get("entry")
            if best and entry and best >= entry * (1.0 + float(config.PAIR_FLOOR_ARM_PCT) / 100.0):
                cb.pos["pair_floor_armed"] = ctx.get("now_s")
                return ("armed", cb.pos)
        return res

    def _check(self, m, pe, cb, books, ctx, reg):
        """No line, no bench, no rule, no guard: only this account's own policy (p4's rest; None for the others)."""
        return self.admit(m, pe, cb, books, ctx)

    def admit(self, m, pe, cb, books, ctx):
        if self.policy == "p4":
            return pair_rest(m.get("book"), cb.trades)
        if self.policy == "pl":
            return pair_late(m.get("book"), pe.get("key"), index_move(ctx))
        if self.policy in EVE_POLICIES:
            return eve_block(self.day, _expiry_of(pe), cb.trades, [books.get(x["book"]) for x in self.members], ctx["now_s"])
        return None

    def _risk_exit(self, cb, books, ctx, held_by):
        """The held trade of "ee"/"e50" reads the option's own price only, so a silent index is no reason to sell it."""
        return None if (cb.pos or {}).get("exit_plan") == "hold" else super()._risk_exit(cb, books, ctx, held_by)

    def _whole_sale(self, ctx, o, pos):
        """(bid, basis, rupees after both charges) for selling the whole position now, or None when no such price can be
        trusted. basis SWEEP = the visible order book covers the size; else a fresh best bid."""
        from . import truefill
        from .summit_entry import fees
        bid, basis = truefill.sell(ctx, o, pos, 0.0)
        ltp = _finite_float(o, "ltp")
        if basis == truefill.LTP or not bid > 0 or (ltp is not None and bid < 0.5 * ltp):  # under half: a junk or torn quote
            return None
        qty, paid = pos["qty"], float(pos.get("fill_entry") or pos["entry"])
        return bid, basis, (bid - paid) * qty - float(pos.get("buy_fee") or 0.0) - fees(qty, bid * qty, False, self.day)

    @staticmethod
    def _quote_usable(ctx, o):
        """a fresh quote of the held option, and the data guard not holding exits back."""
        bo = ctx.get("blackout") or {}
        return (o is not None and o.get("age") is not None and 0 <= o["age"] <= config.EXIT_QUOTE_STALE_S
                and not (bo.get("on") and not bo.get("exits_ok", False)))

    def _hold(self, cb, ctx):
        """"ee" and "e50": the account's own exit; the source book's position is not looked at. Prices are what the whole
        position fetches on the visible order book. The stop, not the target, may also use a fresh best bid when the
        five levels do not cover the size. No price decision while the data is frozen; the clock always sells."""
        pos = cb.pos
        o = (ctx.get("by_key") or {}).get(pos["key"])
        if o and o.get("id") is not None:
            pos["id"] = o["id"]                         # the contract's row moves when the feed restarts
        usable = self._quote_usable(ctx, o)
        reason = px = None
        if usable and _finite_float(o, "ltp"):
            last = pos["last"] = float(o["ltp"])
            pos["best_prem"] = max(pos.get("best_prem") or pos["entry"], last)
            pos["worst_pts"] = min(pos.get("worst_pts") or 0.0, last - pos["entry"])
        if usable:
            from . import truefill
            sale = self._whole_sale(ctx, o, pos)
            if sale:
                bid, basis, net = sale
                qty, paid = pos["qty"], float(pos.get("fill_entry") or pos["entry"])
                if basis == truefill.SWEEP and net >= paid * qty * config.EVE_TARGET_PCT / 100.0:
                    reason = f"TARGET (+{config.EVE_TARGET_PCT:g} % after charges)"
                elif self.policy == "e50" and bid <= paid * (1.0 - config.EVE_STOP_PCT / 100.0):
                    reason = f"STOP (-{config.EVE_STOP_PCT:g} % on the price paid)"
                if reason:
                    px = bid
                    if basis == truefill.SWEEP:
                        pos["exit_basis"] = "visible_bid_vwap"
        if reason is None and config.hm(ctx["now_dt"]) >= config.mins(config.EXPIRY_FLATTEN):
            reason, px = "TIME (%02d:%02d flatten)" % config.EXPIRY_FLATTEN, pos.get("last") or pos["entry"]
            if not usable:
                pos["stale_exit"] = True
        if reason is None:
            return None
        src = pos.get("src")
        closed = paper.close_trade(cb, ctx, px, reason, o)
        self._log(ctx, "exit", book=src, rule=closed.get("rule"), key=closed["key"], exit=closed["exit"],
                  reason=reason, pnl_rs=closed["pnl_rs"], ret_pct=closed["ret_pct"], capital=cb.capital, plan="hold",
                  **exit_fill(self.day, closed))
        self.reason = f"flat after {src} {reason}"
        return ("exit", closed)

    def _open(self, cb, spos, ctx, own):
        p = super()._open(cb, spos, ctx, own)
        if p is not None:
            p["plan_day"] = self.day
            p["exit_plan"] = ("hold" if self.policy in EVE_POLICIES else
                              "premium" if self.policy == "pp" and p.get("src") == PAIR_PLAN_SRC else "source")
            p["source_instance"] = p["src"]
            if self.policy == "pl":                     # evidence: how far Nifty had moved, or None when not readable
                p["index_move_pct"] = index_move(ctx)
            more = {"index_move_pct": p["index_move_pct"]} if self.policy == "pl" else {}
            if self.policy == "cp":                     # fixed here: the day cannot change while the trade is held
                p["day_goal"] = climb_goal(cb.capital, float(p.get("fill_entry") or p["entry"]) * p["qty"])
                p["day_before_pct"] = round(100.0 * (cb.capital / config.START_CAPITAL - 1.0), 2)
                more = {"day_goal": p["day_goal"], "day_before_pct": p["day_before_pct"]}
            self._log(ctx, "management", book=p["src"], key=p["key"], plan=p["exit_plan"], instance=p["src"],
                      policy=self.policy, **more)
        return p

    def _follow(self, cb, books, ctx):
        pos = cb.pos
        if pos.get("exit_plan") == "hold":
            return self._hold(cb, ctx)
        if pos.get("exit_plan") != "premium":
            return super()._follow(cb, books, ctx)      # the source book's own exit is the account's exit
        if ctx.get("risk_only"):
            return None                                 # no underlying price: the base account's risk exit runs
        # as ManagedSummit._follow: paper's own quote checks, pending-exit machinery and clock, on the ACCOUNT's
        # position with Pullback's exit numbers. The Opening-range book keeps its own position and its own exits.
        original = cb.p
        try:
            cb.p = config.VARIANTS[PAIR_PLAN_BOOK]
            closed = paper.check_exit(cb, ctx)
        finally:
            cb.p = original
        if closed is None:
            return None
        self._log(ctx, "exit", book=closed.get("src"), rule=closed.get("rule"), key=closed["key"], exit=closed["exit"],
                  reason=closed["reason"], pnl_rs=closed["pnl_rs"], ret_pct=closed["ret_pct"], capital=cb.capital,
                  plan="premium", **exit_fill(self.day, closed))
        self.reason = f"flat after {closed.get('src')} {closed['reason']}"
        return ("exit", closed)

    def _own_exit(self, cb, books, ctx, held_by):
        """"pf" only: the early profit floor. Armed once the position's best premium (the source book's own running
        best, copied every step) has been PAIR_FLOOR_ARM_PCT % over the entry; then the account sells the first time
        the bid for its WHOLE position on the visible order book is at PAIR_FLOOR_PCT % over the entry or less. Only
        on a fresh, untorn quote; never in a blackout, on an unresolved position or while the source's own exit is
        already waiting for its print. The numbers are read from config at use. The source keeps its own position."""
        if self.policy == "cp":
            return self._climb_exit(cb, ctx, held_by)
        if self.policy != "pf":
            return None
        pos = cb.pos
        if not pos or pos.get("pending") or pos.get("unresolved") or (ctx.get("blackout") or {}).get("on"):
            return None
        try:                                            # a reading that cannot be taken is "not now", never a fault
            entry = float(pos["entry"])
            arm, keep = float(config.PAIR_FLOOR_ARM_PCT), float(config.PAIR_FLOOR_PCT)
            best = pos.get("best_prem")
            if best is None or entry <= 0 or float(best) < entry * (1.0 + arm / 100.0):
                return None                             # not armed: nothing else is read on this step
            line = entry * (1.0 + keep / 100.0)
            o = (ctx.get("by_key") or {}).get(pos["key"])
            if o is None or o.get("age") is None or not 0 <= float(o["age"]) <= config.EXIT_QUOTE_STALE_S:
                return None
            top, ask = float(o.get("bid") or 0.0), float(o.get("ask") or 0.0)
            if not 0 < top <= ask < float("inf"):       # a torn quote is not a price to sell at
                return None
            from .summit_entry import visible_bid
            bid = visible_bid(ctx, o, pos["qty"])       # what the whole position gets, never the best bid alone
            if bid is None or bid > line:
                return None
        except (TypeError, ValueError, KeyError):
            return None
        pos["exit_basis"] = "visible_bid_vwap"
        closed = paper.close_trade(cb, ctx, bid, f"FLOOR (+{keep:g} % after +{arm:g} %)", o)
        closed["pair_floor"] = True
        self._log(ctx, "exit", book=held_by, rule=pos.get("rule"), key=pos["key"], exit=bid, reason=closed["reason"],
                  pnl_rs=closed["pnl_rs"], ret_pct=closed["ret_pct"], capital=cb.capital,
                  **exit_fill(self.day, closed))
        self.reason = f"flat after the profit floor on {held_by}'s trade"
        return ("exit", closed)


    def _climb_exit(self, cb, ctx, held_by):
        """"cp": sell the whole position at the goal set at the purchase (after both charges, order book covering the whole
        size), or once the best bid is at the stop under the price paid. The source book keeps its own position."""
        pos = cb.pos
        if not pos or pos.get("pending") or pos.get("unresolved"):
            return None                                 # the source's own exit is already waiting for its print
        o = (ctx.get("by_key") or {}).get(pos["key"])
        try:                                            # a reading that cannot be taken is "not now", never a fault
            sale = self._whole_sale(ctx, o, pos) if self._quote_usable(ctx, o) else None
            if sale is None:
                return None
            from . import truefill
            bid, basis, net = sale
            goal, paid = pos.get("day_goal"), float(pos.get("fill_entry") or pos["entry"])
            if goal and basis == truefill.SWEEP and net >= paid * pos["qty"] * goal / 100.0:
                reason = f"TARGET (+{goal:g} % after charges, day was {pos.get('day_before_pct') or 0.0:+.1f} %)"
            elif float(o["bid"]) <= paid * (1.0 - config.CLIMB_STOP_PCT / 100.0):   # the best bid: a thin book is no fall
                reason = f"STOP (-{config.CLIMB_STOP_PCT:g} % on the price paid)"
            else:
                return None
        except (TypeError, ValueError, KeyError):
            return None
        if basis == truefill.SWEEP:
            pos["exit_basis"] = "visible_bid_vwap"
        closed = paper.close_trade(cb, ctx, bid, reason, o)
        self._log(ctx, "exit", book=held_by, rule=closed.get("rule"), key=closed["key"], exit=closed["exit"], reason=reason,
                  pnl_rs=closed["pnl_rs"], ret_pct=closed["ret_pct"], capital=cb.capital, **exit_fill(self.day, closed))
        self.reason = f"flat after {held_by} {reason}"
        return ("exit", closed)


def climb_goal(capital, cost):
    """conductor_cp's target for a trade bought now, in % after charges on the money paid, or None for the book's own exit.
    capital = the account's cash before the purchase, cost = what the whole position costs."""
    try:
        capital, cost = float(capital), float(cost)
    except (TypeError, ValueError):
        return None
    start = float(config.START_CAPITAL)
    if not (math.isfinite(capital) and math.isfinite(cost) and capital > 0 and cost > 0):
        return None
    if capital >= start * (1.0 + config.CLIMB_GOOD_DAY_PCT / 100.0):
        return config.CLIMB_PROTECT_PCT
    if capital < start:
        for t in config.CLIMB_TARGETS_PCT:
            if capital + cost * t / 100.0 >= start * (1.0 + config.CLIMB_BACK_PCT / 100.0):
                return t
    return None


def index_move(ctx):
    """Nifty's move from today's open in %, or None when it cannot be read. The open is the exchange's own, sent with every
    index packet, so a late start or a restart does not change it."""
    try:
        i = (ctx.get("_eng") or {}).get("spot_id")
        sp = ctx.get("spot")
        if i is None or sp is None:
            return None
        op, sp = float(ctx["_m"].snap["open"][i]), float(sp)
    except (TypeError, ValueError, KeyError, IndexError, AttributeError):
        return None
    if not (math.isfinite(op) and math.isfinite(sp) and op > 0 and sp > 0):
        return None
    return round(100.0 * (sp / op - 1.0), 3)


def pair_late(book, key, move):
    """conductor_pl's one rule: None, or why an Opening-range signal is left alone. move = index_move()."""
    side = str(key or "").rsplit("|", 1)[-1]
    if book != PAIR_LATE_SRC or move is None or side not in ("CE", "PE"):
        return None
    way = move if side == "CE" else -move
    if way >= config.PAIR_LATE_PCT:
        return f"late: Nifty is already {way:.2f} % from its open in this direction (limit {config.PAIR_LATE_PCT:g} %)"
    return None


def eve_block(day, expiry, trades, sources, now_s):
    """conductor_ee and conductor_e50: None, or why the signal is left alone. The option's own expiry decides the day,
    with the exchange calendar for the session before it, so a holiday moves both."""
    from ..conductor.register import next_trading_day
    try:
        d = datetime.strptime(str(day), "%Y-%m-%d").date()
        e = datetime.strptime(str(expiry), "%Y-%m-%d").date()
    except ValueError:
        return "not traded: the option's expiry date could not be read"
    if e != d and e != next_trading_day(d):
        return "waits: it trades only on expiry day and the session before"
    if trades:
        return "one trade a day: it has had today's"
    for b in sources:
        if b is not None and (any(not t.get("adjustment") for t in b.trades) or (b.pos and b.pos.get("t_in") != now_s)):
            return "not the pair's first trade of the day"
    return None


def pair_rest(book, trades):
    """conductor_p4's one rule, for the engine and the offline twin: None, or why `book` gives the account no trade
    now. trades = the account's closed trades today (a recovery adjustment is not a trade)."""
    lost = sum(1 for t in trades or () if t.get("src") == book and not t.get("adjustment") and (t.get("pnl_rs") or 0) < 0)
    if lost >= config.PAIR_P4_MAX_LOSSES:
        return f"rest: {PAIR_NAMES.get(book, book)} has lost {lost} of this account's trades today; no more from it today"
    return None


AVWAP_LEADER = REGIME_V4_LEAD    # the account's leader: the one book the shadow rule reads


def _offline_avwap(trig, m, t, taken, books):
    day = datetime.fromtimestamp(float(trig), config.IST).date().isoformat()
    no = regime_admit(day, m, t, closed=taken, now_s=float(trig))
    if no is not None or m.get("book") != AVWAP_LEADER:
        return no
    return avwap.refusal(avwap.offline(day, trig), _side_of(t), day)


def _live_depth(book, trade, ctx, kind):
    """Record visible levels only at the fill. Missing data never changes a trade."""
    event = dict(book=book, kind=kind, tin=trade.get("t_in"), key=trade.get("key"), t=ctx.get("now_s"))
    try:
        from .summit_entry import evidence_row
        opt = ctx["by_key"][trade["key"]]
        i = evidence_row(opt, trade["key"])
        if i is None:
            return dict(event, error="quote identity unavailable")
        snap = ctx.get("entry_snap")
        if snap is None:
            snap = ctx["_m"].snap
        px, qty = ("apx", "aq") if kind == "buy" else ("bpx", "bq")
        levels = []
        for x, y in zip(snap[px][i][:5], snap[qty][i][:5]):
            if not (math.isfinite(x) and x > 0 and math.isfinite(y) and y > 0 and float(y).is_integer()):
                break  # no collapsing a hole, or truncating a fractional size
            levels.append([float(x), int(y)])
        size = float(snap["aqty" if kind == "buy" else "bqty"][i])
        event["top_qty"] = int(size) if size > 0 and size.is_integer() else None
        ns = int(snap["depth_ns"][i])
        event.update(age=opt.get("age"), bid=opt.get("bid"), ask=opt.get("ask"), levels=levels,
                     quote_ns=int(snap["recv_ns"][i]), depth_ns=ns,
                     depth_age=round(ctx["now_s"]-ns/1e9, 7) if ns else None)
    except Exception as exc:
        event["error"] = type(exc).__name__
    return event


Y23 = "conductor_y23"            # 23 Dec: the live account exactly as it traded on 23 Dec, a shadow from PAIR_FROM
Y23_FEATURES = "entry_plan_pressure"


def comparison_conductor(day, book_order, name, params):
    """Use the same policy factory during startup and the read-only preflight."""
    if ((config.SUMMIT_COMPARISON or config.SUMMIT_LIVE_PARALLEL)
            and name.startswith("trial_") and name != "trial_summit"):
        from .summit_policy import ManagedSummit
        return ManagedSummit(day, book_order, name, name[6:])
    if name == Y23:
        from .summit_policy import ManagedSummit
        c = ManagedSummit(day, book_order, name, Y23_FEATURES)
        if not config.pair_on(day):                     # an earlier day: the live account itself is this account
            c.members, c.reason = [], "pool empty"
        return c
    if params["shadow_policy"] in PAIR_POLICIES:
        return PairConductor(day, book_order, params["shadow_policy"], name)
    return AdaptiveConductor(day, book_order, params["shadow_policy"], name)


def live_conductor(day, book_order, **kw):
    """The live account ("conductor") of a session day: conductor_summit from config.SUMMIT_FROM (15 Dec, owner),
    the plain Conductor before it. From config.PAIR_FROM (23 Dec, owner) the pair account, a PairConductor."""
    if config.pair_on(day) and str(day) >= summit.FROM:
        return PairConductor(day, book_order, "pair", BOOK, **kw)
    if str(day) >= summit.FROM:
        if config.SUMMIT_FEATURES:
            from .summit_policy import ManagedSummit
            return ManagedSummit(day, book_order, BOOK, config.SUMMIT_FEATURES, **kw)
        try:
            return AdaptiveConductor(day, book_order, "summit", BOOK, **kw)
        except Exception as e:
            # 15 Dec (owner: no market-hour surprises): a fault while building the summit account must not leave the
            # day without an account. The plain account (the one live until 15 Dec) takes its place, and says so in
            # its describe() line and in the engine log.
            c = Conductor(day, book_order, **kw)
            c.summit_fault = f"{type(e).__name__}: {e}"
            return c
    return Conductor(day, book_order, **kw)


def _offline_summit(policy, all_books=None):
    """the summit policies on a recorded day (apex/conductor/account_sim): the same admission and the same
    summit.refuse as the engine, read from the day's research grid. all_books(day) -> {book: [trades]} gives the crowd
    rules every book's trades; without it they read the books the simulator was given. The 14:00 exit is NOT part of
    an admission: research/summit16dec/parity.py re-prices those exits before the simulator runs."""
    def admit(trig, m, t, taken, books):
        day = datetime.fromtimestamp(float(trig), config.IST).date().isoformat()
        no = regime_admit(day, m, t, closed=taken, now_s=float(trig), extra=(summit.FILL,))
        if no is not None:
            return no
        tb = all_books(day) if all_books is not None else {n: (v or {}).get("trades") for n, v in (books or {}).items()}
        return summit.refuse(m.get("book"), _side_of(t), t.get("strike"), float(trig), taken,
                             summit.OfflineEnv(day, t, tb), summit.rules_for(policy, day))
    return admit


def offline_admit(policy):
    """The AdaptiveConductor policies for apex/conductor/account_sim (saved trades of one day): admit(trig, m, t, taken,
    books) -> None or the refusal text. Same rules as the engine: the side tape holds c20-family trades closed by the
    trigger second, the whipsaw reads the account's own closed trades."""
    def sidelock(trig, m, t, taken, books):
        sd = _side_of(t)
        rows = []
        for name in SIDE_TAPE_BOOKS:
            for x in ((books.get(name) or {}).get("trades") or []):
                if not x.get("adjustment") and x.get("t_out") is not None and float(x["t_out"]) <= trig and _side_of(x) == sd:
                    rows.append((float(x["t_out"]), 1 if (x.get("pnl_rs") or 0) > 0 else 0))
        rows.sort()
        last = [w for _, w in rows[-SIDE_N:]]
        if len(last) >= SIDE_MIN and len(last) - sum(last) > sum(last):
            return f"side lock: c20 {sd} today {sum(last)} won, {len(last) - sum(last)} lost (last {len(last)})"
        return None

    def whipsaw(trig, m, t, taken, books):
        if len(taken) >= 2:
            a, b = taken[-2], taken[-1]
            if a["pnl_rs"] < 0 and b["pnl_rs"] < 0 and _side_of(a) != _side_of(b) and trig - float(b["t_out"]) < WHIPSAW_S:
                return "whipsaw pause"
        return None

    xs = {}

    def xswitch(trig, m, t, taken, books):
        from datetime import datetime
        day = datetime.fromtimestamp(float(trig), config.IST).date().isoformat()
        if _expiry_of(t) != day:
            return None if m.get("book") != XS_BOOK else f"expiry switch: {XS_BOOK} trades expiry days only"
        if day not in xs:
            xs[day] = xswitch_mode(day)[0]
        return None if (m.get("book") == XS_BOOK) == (xs[day] == "fade") else f"expiry switch: {xs[day]} mode today"
    return {"sidelock": sidelock, "whipsaw": whipsaw, "prexp": lambda trig, m, t, taken, books: None,
            "normal_duo": lambda trig, m, t, taken, books: normal_duo_block(
                datetime.fromtimestamp(float(trig), config.IST).date().isoformat(), t),
            "regime": lambda trig, m, t, taken, books: regime_admit(
                datetime.fromtimestamp(float(trig), config.IST).date().isoformat(), m, t, closed=taken, now_s=float(trig)),
            "avwap": _offline_avwap,
            **{k: (lambda trig, m, t, taken, books, spec=spec: regime_admit(
                datetime.fromtimestamp(float(trig), config.IST).date().isoformat(), m, t, closed=taken, now_s=float(trig),
                **shadow_kw(spec, datetime.fromtimestamp(float(trig), config.IST).date().isoformat(), t)))
               for k, spec in REGIME_SHADOW.items()},
            **{k: _offline_summit(k) for k in SUMMIT_POLICIES},
            "fade": lambda trig, m, t, taken, books: None,
            "fadeonly": lambda trig, m, t, taken, books: None, "xswitch": xswitch,
            "rtfirst": lambda trig, m, t, taken, books: None, "v1": lambda trig, m, t, taken, books: None,
            "main": lambda trig, m, t, taken, books: None, "candidate": lambda trig, m, t, taken, books: None,
            # 23 Dec: the pair accounts' admission. The floor (pf) and the premium plan (pp) are exits, not admissions,
            # and saved trades do not hold Nifty's open (pl): the offline twin gives those three the plain pair's trades.
            **{k: (lambda trig, m, t, taken, books: None) for k in PAIR_POLICIES if k != "p4"},
            # 30 Dec: the entries of conductor_ee and conductor_e50. Their exits are their own and are not in saved trades.
            **{k: (lambda trig, m, t, taken, books: eve_block(
                datetime.fromtimestamp(float(trig), config.IST).date().isoformat(), _expiry_of(t), taken, (), float(trig)))
               for k in EVE_POLICIES},
            "p4": lambda trig, m, t, taken, books: pair_rest(m.get("book"), taken),
            **{f: (lambda trig, m, t, taken, books: None) for f in tuple(SHADOW_FILLERS) + tuple(LEADER_SWAP)},
            **{g: (lambda trig, m, t, taken, books, rid=rid: None if tier_of(m) != 1 else rules.check_rule(
                rid, dict(t.get("weather_trig") or {}, **rules.derived(t.get("weather_trig"))), {}, None))
               for g, rid in GUARDS.items()}}[policy]
