"""
Paper trading — the owner's rule exactly, on paper.

  capital = ₹1,00,000 at the start of each trading day
  lots    = floor(capital / (premium x 65))        all-in, every trade
  after each exit: capital += P&L (gross; slippage and charges ignored — owner,
  17 Oct 2026). Bid/ask at entry and exit are recorded alongside for reference.

v1 trigger (D-033), evaluated every 100 ms by each variant's book:
  1. impulse   : Nifty-futures 15-s z >= m*  (in direction d)
  2. structure : weighted basket synchrony S_d >= s*
  3. not late  : |futures move since episode onset| <= L* x sigma15, and
                 ATM IV up <= 1.5 vol points since onset
  plus: flat, inside 09:25-LAST_ENTRY (15:30 from 7 Dec 2026; 15:15 before) (0DTE: no entries after 14:45), once per episode.
Exits (the only four):
  * stop      : futures moves d* against the entry
  * trail     : once futures is +d* (1R) in favour, stop = best - d*
  * thesis    : synchrony flips — opposite-direction S >= s* with z >= 1 against
  * time      : flat at FLATTEN_AT (15:40 from 7 Dec 2026; 15:25 before, and still 15:25 for a contract on its expiry day); 0DTE flat at 15:00 unless |delta| >= 0.9
Advisors' would-have verdicts are stored with every trade for the learning loop.
"""
import json
import math
import operator
import os
import random
import threading
import time
from datetime import date, timezone
from itertools import repeat

import numpy as np

from .. import fsutil
from .. import config
from . import weather5 as _w5
from . import gen3 as _g3
from . import pred as _pd

LAST_LOAD_ERROR = ""        # C-43: why the last load_books() found no usable books ("" = fine)
LAST_LOAD_NOTE = ""         # 10 Nov: a warning about the last load_books() that did not stop it ("" = none)


_TOKEN = operator.attrgetter("_change_token")


class ClosedTrade(dict):
    """10 Nov (docs/38 O2): a closed trade that counts its own changes. The save cache keeps a closed trade's JSON text
    and used to re-serialise only when a field was ADDED; the Conductor rewrites existing fields (exit_bid, t_out,
    hold_s ...) after close_trade() returns, so the cache could have written the old values. Every write through the
    dict bumps _rev and the cache keys on it. A change INSIDE a nested value does not pass through here: call
    touch(trade) after one (the rolling audit and the uncached final save catch any that is missed)."""
    _rev = 0

    def __init__(self, *args, **kwargs):
        # The same-length trade list can contain a different record with
        # the very same numeric revision. A fresh identity prevents both
        # replacement and reordering from fooling a per-book cache.
        if hasattr(self, "_change_token"):
            self._changed()
        else:
            self._change_token = object()
        super().__init__(*args, **kwargs)

    def _changed(self):
        self._rev += 1
        self._change_token = object()

    def __setitem__(self, k, v):
        self._changed()
        dict.__setitem__(self, k, v)

    def __delitem__(self, k):
        self._changed()
        dict.__delitem__(self, k)

    def update(self, *a, **kw):
        self._changed()
        dict.update(self, *a, **kw)

    def pop(self, *a):
        self._changed()
        return dict.pop(self, *a)

    def popitem(self):
        self._changed()
        return dict.popitem(self)

    def setdefault(self, k, d=None):
        self._changed()
        return dict.setdefault(self, k, d)

    def clear(self):
        self._changed()
        dict.clear(self)

    def __ior__(self, other):
        self._changed()
        dict.update(self, other)
        return self

    def __reduce__(self):                     # copy / pickle as a plain mapping of the same class
        return (type(self), (dict(self),))


def touch(trade):
    """Say that a closed trade changed in a way its dict cannot see (a nested value). The next save re-serialises it."""
    if isinstance(trade, ClosedTrade):
        trade._changed()
    else:
        _TRADE_JSON["m"].pop(id(trade), None)
    return trade
_REPLACE_TRIES = 5          # C-99: Windows (AV / indexer / OneDrive) can briefly lock the target
_REPLACE_WAIT_S = 0.2
_REPLACE_BUDGET_S = 3.0       # 13 Nov: was 5 tries 0.2 s apart; Defender can hold a fresh 7 MB file longer


class Book:
    def __init__(self, name, params, day):
        self.name = name
        self.p = dict(params)
        self.day = day
        self.capital = config.START_CAPITAL
        self.pos = None
        self.trades = []
        self.fired_episodes = set()
        self.blocked = ""
        self.ctl = {}              # control-book scratch (not persisted): momentum arming, pending fire

    # ── persistence ────────────────────────────────────────────────────────
    def to_json(self):
        # D-124: what a same-day restart must not forget — the last exit time (cool-down) and the spot
        # book's "one trade per swing" mark — travels with the book
        return {"name": self.name, "p": self.p, "day": self.day, "capital": self.capital,
                "pos": self.pos, "trades": self.trades, "fired": sorted(self.fired_episodes),
                "last_exit_s": getattr(self, "last_exit_s", None), "swing_last": self.ctl.get("swing_last"),
                "pb_done": self.ctl.get("pb_done"), "orb_done": self.ctl.get("orb_done"),
                "nb": self.ctl.get("nb"),               # 25 Dec: noise_brk: [day, the opening forward, side of the band]
                "md": self.ctl.get("md"),               # 31 Dec: mem_day: the falls it knows and has used, as finished JSON text
                "reentry": self.ctl.get("reentry"),
                "lapsed_signals": self.ctl.get("lapsed_signals"),   # 25 Dec (docs/193): record only
                "owner": self.ctl.get("owner")}      # 8 Nov: the Conductor's pending owner (apex/engine/conductor.py)

    @classmethod
    def from_json(cls, d):
        b = cls(d["name"], d["p"], d["day"])
        b.capital = d["capital"]; b.pos = d["pos"]
        b.trades = [t if isinstance(t, ClosedTrade) else ClosedTrade(t) for t in d["trades"]]   # 10 Nov (O2)
        b.fired_episodes = set(d.get("fired", []))
        if d.get("last_exit_s") is not None:
            b.last_exit_s = d["last_exit_s"]
        if d.get("swing_last"):
            b.ctl["swing_last"] = d["swing_last"]
        if d.get("pb_done"):
            b.ctl["pb_done"] = d["pb_done"]
        if d.get("orb_done"):
            b.ctl["orb_done"] = d["orb_done"]
        if d.get("nb"):
            b.ctl["nb"] = d["nb"]
        if d.get("md"):
            b.ctl["md"] = d["md"]
        if d.get("reentry"):
            b.ctl["reentry"] = d["reentry"]
        if d.get("lapsed_signals"):
            b.ctl["lapsed_signals"] = d["lapsed_signals"]
        if d.get("owner"):
            b.ctl["owner"] = d["owner"]
            # Source requests are intentionally transient. Leave the owner for
            # the normal match/release path and report why it may be released.
            b.ctl["_restored_owner"] = d["owner"]
        return b

    # ── stats ──────────────────────────────────────────────────────────────
    def _stats_totals(self):
        """10 Nov (docs/41 section 13): the dashboard asks every book for this at every publish, and it used to walk
        every closed trade each time (7.9 ms a publish by the close of 9 Nov, 105 books). The sums are now kept
        until a trade is added or any closed trade is written to (ClosedTrade counts its own changes). A book whose
        trades are plain dicts is computed every time, as before. Same numbers either way."""
        try:
            key = tuple(map(_TOKEN, self.trades)) if self.trades else ()
        except AttributeError:
            key = None
        c = self.__dict__.get("_stats")
        if key is None or c is None or c[0] != key:
            # docs/186 A10: a closed row whose pnl_pts / pnl_rs is missing or not a finite number is left out of the
            # sums and counted (c[7]); it used to raise here and stop every book's publish. Healthy books: same numbers.
            ok = [t for t in self.trades if _readable(t.get("pnl_pts")) and _readable(t.get("pnl_rs"))]
            pts = [t["pnl_pts"] for t in ok]
            wins = [x for x in pts if x > 0]
            c = (key, len(self.trades), len(wins), round(sum(pts), 2), round(sum(t["pnl_rs"] for t in ok), 0),
                 round(100.0 * len(wins) / len(pts), 1) if pts else None,
                 _account_totals(self.trades),    # docs/184 (183 C-02): the account's own money, BESIDE the above
                 len(self.trades) - len(ok))
            if key is not None:
                self._stats = c
        return c

    def stats(self):
        return self._stats_row(self._stats_totals())

    def _stats_row(self, c):
        row = {"name": self.name, "trades": c[1], "wins": c[2],
               "pnl_pts": c[3],
               "pnl_rs": c[4],
               "capital": round(self.capital, 0),
               "win_rate": c[5],
               "open": bool(self.pos)}
        if len(c) > 6 and c[6] is not None:
            # docs/184 (183 C-02). Only a book that holds true-fill trades gets this key, so every other book's row
            # is exactly what it was. The eight fields above keep their meaning (the SOURCE's prices, before
            # charges): they are what was published before and nothing here replaces them.
            row["acct"] = _account_row(c[6], self.capital)
        if len(c) > 7 and c[7]:
            row["unreadable"] = c[7]              # docs/186 A10: closed rows left out of the sums above (only when > 0)
        return row


def _readable(v):
    """docs/186 A10: a finite number that can be summed (never None, text or a bool)."""
    try:
        return v is not None and not isinstance(v, (bool, str)) and math.isfinite(v)
    except (TypeError, ValueError):
        return False


_FILL_WORD = {"sweep": "order book", "touch": "top quote", "ltp": "no quote (rule price)"}


def fill_basis(t):
    """docs/184 (183 C-02): how each leg of an account's trade was priced, in the words the screen and the log use.
    None for a trade that is not a true-fill account trade (a source book, an earlier session). `sell` is None while
    the position is open. `estimated` is True when any leg was not the whole quantity through the visible order
    book: a top quote is kinder than a real order of that size, and "no quote" is the rule's own price.
    Reads the trade, writes nothing; no rule and no price calls this."""
    if not t or not t.get("true_fill"):
        return None
    fin = t.get("fill_in")
    closed = "fill_out" in t
    fout = t.get("fill_out") if closed else None
    buy = _FILL_WORD.get(fin, "unknown")
    sell = _FILL_WORD.get(fout, "unknown") if closed else None
    return {"buy": buy, "sell": sell, "text": f"buy {buy}" + (f" · sell {sell}" if closed else ""),
            "estimated": fin != "sweep" or (closed and fout != "sweep"),
            "unpriced": "ltp" in (fin, fout)}


def _account_totals(trades):
    """docs/184 (183 C-02): what an account's closed trades did to its CASH. None for a book with no true-fill trade.

    Book.stats() counts a win on positive SOURCE points and sums SOURCE-price rupees (pnl_pts, pnl_rs): right for a
    source book, and kept as it is because those are the figures the page always showed. An account's capital moves
    by net_rs (paper.close_trade), so on the true-fill days the two can have opposite signs. This walks the same
    trades once more and keeps three piles apart, each the amount that pile moved the capital by:
      true-fill closes        net_rs   (wins / losses by its sign; legs counted by pricing method)
      recovery adjustments    net_rs or pnl_rs, whichever moved the capital (never a win or a loss)
      other rows              pnl_rs   (a row with no true fill in the same book)
    A row whose amount is missing makes its pile unknown (None); it is never read as zero."""
    if not any(t.get("true_fill") for t in trades):
        return None
    n = wins = losses = flat = unknown = unpriced = adj_n = old_n = 0
    net = ref = fee = adj = old = 0.0
    adj_ok = old_ok = ref_ok = fee_ok = True
    incomplete = rule_gain_cash_loss = rule_loss_cash_gain = 0

    def amount(v):
        return None if isinstance(v, bool) else _num(v)
    legs = {"sweep": 0, "touch": 0, "ltp": 0}
    for t in trades:
        true = bool(t.get("true_fill"))
        move = amount(t.get("net_rs") if true else t.get("pnl_rs"))
        if t.get("adjustment"):
            adj_n += 1
            if move is None:
                adj_ok = False
            else:
                adj += move
        elif not true:
            old_n += 1
            if move is None:
                old_ok = False
            else:
                old += move
        else:
            n += 1
            for k in ("fill_in", "fill_out"):
                if t.get(k) in legs:
                    legs[t[k]] += 1
            unpriced += bool(t.get("unpriced") or "ltp" in (t.get("fill_in"), t.get("fill_out")))
            gross, charges = amount(t.get("pnl_rs")), amount(t.get("fees_rs"))
            ref_ok &= gross is not None
            fee_ok &= charges is not None and charges >= 0
            ref += gross or 0.0
            fee += charges or 0.0
            # Cash can reconcile even if the evidence for a leg is lost.
            incomplete += (move is None or gross is None or charges is None or charges < 0
                           or amount(t.get("buy_fee")) is None      # docs/186 A6: purchase charge lost = zero booked
                           or t.get("fill_in") not in legs or t.get("fill_out") not in legs
                           or (amount(t.get("fill_entry")) or 0) <= 0 or (amount(t.get("fill_exit")) or 0) <= 0)
            if move is None:
                unknown += 1
            else:
                # Explain where the account and the source history disagree
                # without feeding the cash result back into Summit's rules.
                if gross is not None:
                    rule_gain_cash_loss += gross > 0 > move
                    rule_loss_cash_gain += gross < 0 < move
                net += move
                wins += move > 0
                losses += move < 0
                flat += move == 0
    return {"trades": n, "wins": wins, "losses": losses, "flat": flat, "unknown": unknown,
            "net_rs": None if unknown else round(net, 2) + 0.0, "ref_rs": round(ref, 2) + 0.0 if ref_ok else None,
            "fees_rs": round(fee, 2) + 0.0 if fee_ok else None, "legs": legs, "incomplete": incomplete,
            "estimated": bool(legs["touch"] or legs["ltp"] or incomplete),
            "unpriced": unpriced, "rule_gain_cash_loss": rule_gain_cash_loss,
            "rule_loss_cash_gain": rule_loss_cash_gain,
            "adj_n": adj_n, "adj_rs": round(adj, 2) + 0.0 if adj_ok else None,
            "legacy_n": old_n, "legacy_rs": round(old, 2) + 0.0 if old_ok else None}


def _account_row(a, capital):
    """The published copy of _account_totals plus the cash bridge: opening cash (START_CAPITAL, fresh every day)
    + true-fill net closes + recovery adjustments + other rows = closing cash. `residual_rs` is what that leaves
    unexplained and `reconciled` says whether it is nothing; both are None when any pile is unknown."""
    out = dict(a, legs=dict(a["legs"]))
    close = _num(capital)
    parts = (a["net_rs"], a["adj_rs"], a["legacy_rs"])
    day = None if None in parts else round(sum(parts), 2) + 0.0
    residual = (None if day is None or close is None
                else round(close - config.START_CAPITAL - day, 2) + 0.0)
    out.update(open_rs=float(config.START_CAPITAL), close_rs=None if close is None else round(close, 2),
               day_rs=day, residual_rs=residual, reconciled=None if residual is None else abs(residual) < 0.005)
    return out


def entry_dir(book, ctx):
    """Direction a book would trade now: the spike leg for the straddle_spike book, else the domino's."""
    if book.p.get("spike"):
        sp = (ctx.get("straddle_watch") or {}).get("spike")
        if sp:
            return 1 if sp["leg"] == "CE" else -1
    if book.ctl.get("dir"):                  # control books decide their own direction at fire time
        return book.ctl["dir"]
    return ctx["domino"]["dir"]


def spike_leg(ctx, leg=None):
    """A leg of the anchored straddle as an option row (default: the spiking leg), or (None, reason)."""
    sw = ctx.get("straddle_watch") or {}
    if leg is None:
        sp = sw.get("spike")
        if not sp:
            return None, "no straddle spike"
        leg = sp["leg"]
    if sw.get("K") is None:
        return None, "straddle watch has no strike yet"
    now = ctx.get("now_dt")
    if now is not None and now.date().isoformat() == ctx.get("w0") \
            and config.hm(now) >= config.mins(config.ZERO_DTE_NO_ENTRY):
        # council m26: the watched straddle is this week's; on expiry day after the 0DTE cut-off a
        # leg bought now is flattened at the next step (ZERO_DTE_FLATTEN), burning the spike.
        return None, "expiry day: no 0DTE straddle-leg entries after %02d:%02d" % config.ZERO_DTE_NO_ENTRY
    o = ctx["by_key"].get(f"NIFTY|OPT|{ctx['w0']}|{int(sw['K'])}|{leg}")
    if not o or not o["ltp"]:
        return None, f"no quote for {int(sw['K'])} {leg}"
    if not (config.MIN_PREMIUM <= o["ltp"] <= config.MAX_PREMIUM):
        return None, f"{int(sw['K'])} {leg} premium {o['ltp']:.1f} outside {config.MIN_PREMIUM:.0f}-{config.MAX_PREMIUM:.0f}"
    if o["age"] >= 15:
        return None, f"{int(sw['K'])} {leg} quote is {o['age']:.0f} s old"
    dl = o.get("delta")
    if dl is None or abs(dl) < config.MIN_ABS_DELTA:      # 7 Nov (owner): ATM / ITM only, like every other book
        return None, (f"{int(sw['K'])} {leg} |delta| {abs(dl):.2f} < {config.MIN_ABS_DELTA:.2f} (ATM/ITM only)"
                      if dl is not None else f"{int(sw['K'])} {leg} has no delta yet")
    return o, ""


def bound_contract(ctx, want):
    """11 Nov (docs/42 finding A): a forecast book buys exactly the contract its forecast was made for, or nothing.
    The owner's floors still hold (premium range, fresh quote, ATM/ITM delta, the expiry-day cut-off). Another
    strike is never substituted: the forecast of one option says nothing about another."""
    strike, rr = want[0], want[1]
    tag = f"{int(strike)} {rr}"

    def no(why):
        return None, f"forecast contract {tag} not bought: {why}; no other contract is substituted"
    exp = want[3] if len(want) > 3 and want[3] else ctx.get("w0")
    if exp != ctx.get("w0"):                              # the forecast was for another expiry: never carried over
        return no(f"its expiry {exp} is not the near week {ctx.get('w0')}")
    now = ctx.get("now_dt")
    if now is not None and now.date().isoformat() == ctx.get("w0") and config.hm(now) >= config.mins(config.ZERO_DTE_NO_ENTRY):
        return no("expiry day, after the entry cut-off")
    o = (ctx.get("by_key") or {}).get(f"NIFTY|OPT|{exp}|{int(strike)}|{rr}")
    if not o or not o.get("ltp"):
        return no("no quote")
    if not (config.MIN_PREMIUM <= o["ltp"] <= config.MAX_PREMIUM):
        return no(f"premium {o['ltp']:.1f} outside {config.MIN_PREMIUM:.0f}-{config.MAX_PREMIUM:.0f}")
    ag = o.get("age")
    if ag is None or ag >= 15:
        return no("quote is stale")
    dl = o.get("delta")
    if dl is None or abs(dl) < config.MIN_ABS_DELTA:
        return no("no delta yet" if dl is None else f"|delta| {abs(dl):.2f} < {config.MIN_ABS_DELTA:.2f} (ATM/ITM only)")
    return o, ""


def choose_contract(ctx, d, book=None):
    """v1 rule (D-036): DTE delta band -> nearest-the-money strike inside the band.
    The straddle_spike book buys the spiking leg itself instead.
    Returns the option dict or (None, reason)."""
    if book is not None and book.p.get("gen") in config.PRED_BOOKS and book.ctl.get("want"):
        return bound_contract(ctx, book.ctl["want"])
    if book is not None and book.p.get("spike"):
        return spike_leg(ctx)
    if book is not None and book.p.get("momentum"):
        return spike_leg(ctx, book.ctl.get("leg"))
    now = ctx["now_dt"]
    opts = ctx["options"]                 # list of dicts with id, strike, rr, week, expiry, ltp, delta, age
    rr = "CE" if d > 0 else "PE"
    w0_exp = ctx["w0"]
    zero_dte = now.date().isoformat() == w0_exp
    hmn = config.hm(now)
    week, band = 0, None
    if zero_dte and not config.ZERO_DTE_USE_NEXTWEEK:
        # D-108 (owner): expiry day = this week's expiring contract only, until the 0DTE cut-off
        if hmn >= config.mins(config.ZERO_DTE_NO_ENTRY):
            return None, "expiry day: no entries after %02d:%02d" % config.ZERO_DTE_NO_ENTRY
        band = config.DELTA_BANDS["zero_am"]
    elif zero_dte:
        if hmn >= config.mins(config.ZERO_DTE_NO_ENTRY):
            week, band = 1, config.DELTA_BANDS["nextweek"]
        elif hmn >= config.mins(config.ZERO_DTE_NEXTWEEK_FROM):
            week, band = 1, config.DELTA_BANDS["nextweek"]
        else:
            band = config.DELTA_BANDS["zero_am"]
    else:
        dte = (np.datetime64(w0_exp) - np.datetime64(now.date().isoformat())).astype(int)
        band = config.DELTA_BANDS["ge3"] if dte >= 3 else config.DELTA_BANDS["1to2"]
    lo, hi = band
    cands = [o for o in opts if o["rr"] == rr and o["week"] == week and o.get("delta") is not None
             and o["ltp"] and config.MIN_PREMIUM <= o["ltp"] <= config.MAX_PREMIUM and o["age"] < 15]
    dt = (book.p.get("delta_target") if book is not None else None) or 0.0
    if dt > 0 and not zero_dte:
        # 28 Oct (team 04): all-in, the -10 % stop caps the loss at any strike but the win scales with delta/premium;
        # the band's lowest |delta| >= 0.52 is one step ITM. Nearest |delta| 0.46 within 0.42-0.52 instead.
        near = [o for o in cands if 0.42 <= abs(o["delta"]) <= 0.52]
        if near:
            return min(near, key=lambda o: abs(abs(o["delta"]) - dt)), ""
    inband = [o for o in cands if lo <= abs(o["delta"]) <= hi]
    if inband:
        return min(inband, key=lambda o: abs(o["delta"])), ""
    above = [o for o in cands if abs(o["delta"]) >= lo]
    if above:
        # observer for O-12 (C-84): flag the out-of-band fallback on a COPY, never on the shared row
        return dict(min(above, key=lambda o: abs(o["delta"])), _fallback=True), ""
    return None, f"no {rr} in delta band {lo:.2f}-{hi:.2f}"


def _signal_snapshot(ctx, d):
    """D-115: the entry conditions as numbers, in the trade's direction, so the next review is a query."""
    dom = ctx.get("domino") or {}
    rg = ctx.get("regime") or {}
    f = lambda x: (round(float(x), 2) if x is not None and x == x else None)
    return {"r15": f((dom.get("r15") or 0.0) * d), "z": f((dom.get("z") or 0.0) * d),
            "sigma15": f(dom.get("sigma15")), "S": f(dom.get("S_up") if d > 0 else dom.get("S_dn")),
            "S_novol": f(dom.get("S_up_nv") if d > 0 else dom.get("S_dn_nv")),
            "trend30": f((ctx.get("trend30") or 0.0) * d) if ctx.get("trend30") is not None else None,
            "range5": f(ctx.get("range5")), "regime": rg.get("state"), "regime_dir": rg.get("dir"),
            "fut_mid": f(ctx.get("fut")), "fut_ltp": f(ctx.get("fut_ltp")),
            "iv_rise": f(ctx.get("iv_rise_since_onset")), "ep_type": (ctx.get("episode") or {}).get("type")}


def _spot_expiry_day(ctx, now):
    # The engine already computed the date for this step. Standalone callers
    # and copies with a different expiry still need the direct comparison.
    w0 = ctx.get("w0")
    clock = ctx.get("_entry_clock")
    if clock and clock[0] is now and clock[1] == w0:
        return clock[3]
    return now.date().isoformat() == w0


def evaluate_spot_breakout(book, ctx):
    """D-116 (council 4, member m28 'R2'; red-teamed by m30): Nifty SPOT breaks its previous N-minute
    range -> buy the option in the break's direction. The weekly options price off spot, not off the
    27-Oct future the rest of the engine reads (19 Oct: the future ran 4-30 pts away from spot in the
    afternoon). Two numbers: the look-back (spot_dc seconds) and the spot trail (spot_trail pts, exit).
    'One trade per swing' (no parameter): after a trade, the same direction needs spot beyond that
    trade's best spot. Optional expiry-day entry end (spot_expiry_end)."""
    p = book.p
    fill = False
    mode = p.get("entry_mode")
    if mode == "orb":                                       # D-141 (council 9 T08): opening-range breakout
        return evaluate_orb(book, ctx)
    if mode == "pullback":                                   # D-134: the pullback book has its own entry
        if not (p.get("dte0_retest") and _spot_expiry_day(ctx, ctx["now_dt"])):  # D-137: dual book
            fire, why = evaluate_pullback(book, ctx)
            if fire or not p.get("rt_fill"):
                return fire, why
            if _pullback_closed(book, ctx):                   # 7 Nov: "too late" / range mode / stale / data gap
                return fire, why                              # binds the filler too (it used to trade past 14:45)
            fill = True                                       # 28 Oct (team 15): flat -> a retest filler may trade
    hi, lo, sp = ctx.get("spot_hi"), ctx.get("spot_lo"), ctx.get("spot")
    if hi is None or lo is None or sp is None:
        book.ctl.pop("rt", None)                              # D-131: an armed break does not survive a data hole
        return False, "spot range warming"
    age = ctx.get("spot_age")
    if age is not None and age > config.SPOT_STALE_S:        # D-124: a frozen index is not a breakout
        book.ctl.pop("rt", None)
        return False, f"spot quote {age:.0f} s old (limit {config.SPOT_STALE_S:.0f} s)"
    now = ctx["now_dt"]
    end = p.get("spot_expiry_end")
    if end and _spot_expiry_day(ctx, now) and config.hm(now) >= config.mins(tuple(end)):
        book.ctl.pop("rt", None)
        return False, "expiry day: spot breakout stops at %02d:%02d" % tuple(end)
    ext = p.get("retest_ext") or 0.0
    rt = book.ctl.get("rt") if ext > 0 else None
    note = ""
    if rt:                                                   # D-131: a break is ARMED at its level; judge it first
        tol = p.get("retest_tol") or 0.0
        fail, win = p.get("retest_fail") or 0.0, p.get("retest_window_s") or 0
        rel = (sp - rt["L"]) * rt["d"]
        rt["run"] = max(rt.get("run") or 0.0, rel)            # 27 Oct: how far it ran beyond the level (trigger strength)
        side = "CE" if rt["d"] > 0 else "PE"
        if rel < -fail:
            book.ctl.pop("rt", None)
            note = f"; level {rt['L']:.1f} lost by {-rel:.1f} pts, break cancelled"
        elif ctx["now_s"] - rt["t"] > win:
            book.ctl.pop("rt", None)
            note = f"; no retest of {rt['L']:.1f} within {win} s, break cancelled"
        elif not rt["ext"]:
            if rel >= ext:
                rt["ext"] = True
                rt["ext_px"] = sp
                return False, f"{side} armed: spot {sp:.1f} is {rel:.1f} pts beyond {rt['L']:.1f}; waiting for the pullback"
            return False, f"{side} armed: waiting for spot to run {ext:.0f} pts beyond {rt['L']:.1f} (now {rel:+.1f})"
        elif rel <= tol:
            book.ctl.pop("rt", None)
            book.ctl.update({"dir": rt["d"], "fire_id": -(SPOT_ID0 + int(ctx["now_s"])), "ep_type": "SPOT-RETEST",
                             "trig_str": round(rt.get("run") or 0.0, 1), "trig_unit": "pt run beyond the level"})
            if fill:
                book.ctl.update({"fill": True, "ep_type": "SPOT-RETEST-FILL"})
                book.ctl.pop("trig_str", None)
            return True, (f"spot {sp:.1f} came back to the broken {p['spot_dc'] // 60}-min "
                          f"{'high' if rt['d'] > 0 else 'low'} {rt['L']:.1f} and held ({rel:+.1f} pts) after running {ext:.0f}+")
        else:
            return False, f"{side} armed: pullback to {rt['L']:.1f} awaited (spot {rel:+.1f} pts beyond, needs <= {tol:.0f})"
    d = 1 if sp > hi else (-1 if sp < lo else 0)
    if d == 0:
        # The range is common to the snapshot. An armed break can still have
        # a book-specific cancellation note, appended even on a cache hit.
        cache = ctx.get("_step_cache") if type(ctx) is dict else None
        if (type(cache) is dict and type(sp) is type(lo) is type(hi) is float
                and type(p) is dict and type(dc := p["spot_dc"]) is int):
            prior = cache.get("spot_range")
            if prior and prior[0] is sp and prior[1] is lo and prior[2] is hi and prior[3] == dc:
                return False, prior[4] + note
        else:
            cache = None
        text = f"spot {sp:.1f} inside its {p['spot_dc'] // 60}-min range {lo:.1f}-{hi:.1f}"
        if cache is not None:
            cache["spot_range"] = sp, lo, hi, dc, text
        return False, text + note
    if p.get("swing", True):
        last = book.ctl.get("swing_last")       # D-122: only the LAST trade's swing counts (m28 harness rule)
        lb = last["best"] if (last and last["d"] == d) else None
        if lb is not None and (sp - lb) * d <= 0:
            return False, f"same swing: spot must pass {lb:.1f} before another {'CE' if d > 0 else 'PE'}" + note
    lvl = hi if d > 0 else lo
    if ext > 0:                                  # D-131: arm the break; do not buy the first second of it
        book.ctl["rt"] = {"d": d, "L": lvl, "t": ctx["now_s"], "ext": False}
        return False, (f"{'CE' if d > 0 else 'PE'} armed: spot {sp:.1f} broke its {p['spot_dc'] // 60}-min "
                       f"{'high' if d > 0 else 'low'} {lvl:.1f}; no entry until it runs {ext:.0f} pts and pulls back" + note)
    book.ctl.update({"dir": d, "fire_id": -(SPOT_ID0 + int(ctx["now_s"])), "ep_type": "SPOT-BREAKOUT"})
    return True, (f"spot {sp:.1f} broke its {p['spot_dc'] // 60}-min {'high' if d > 0 else 'low'} "
                  f"{lvl:.1f}")


def _track_gap(book, ctx):
    """28 Oct (team 01): remember the last data gap (engine blackout or a stale spot quote) of pb_gap_block_s or more.
    On 28 Oct the feed froze 10:31-10:38 and the 10:47 pullback was measured on prices that never traded."""
    bo = ctx.get("blackout") or {}
    sa = ctx.get("spot_age")
    stale = bool(bo.get("on")) or (sa is not None and sa > config.SPOT_STALE_S)
    now = ctx["now_s"]
    if stale:
        book.ctl.setdefault("gap_s", now - (sa if (sa is not None and sa < 3600) else 0.0))
    elif book.ctl.get("gap_s") is not None:
        g0 = book.ctl.pop("gap_s")
        if now - g0 >= book.p["pb_gap_block_s"]:
            book.ctl["gap_last"] = {"s": round(g0, 1), "e": round(now, 1)}


def _pullback_closed(book, ctx):
    """7 Nov: the pullback book's book-wide prohibitions, which also bind its retest filler (rt_fill). The filler is
    meant for "no setup yet", not for "no entries now": past pb_entry_end, range mode, a stale spot quote, or an
    impulse window that held a data gap. (Before this, the filler traded on any "no" and entered after 14:45, even
    after the 15:00 book flatten, which closed it a second later: 41 trades, -Rs 43,293 live, 29 Oct - 6 Nov.)"""
    p = book.p
    age = ctx.get("spot_age")
    if age is not None and age > config.SPOT_STALE_S:
        return True
    end = p.get("pb_entry_end")
    if end and config.hm(ctx["now_dt"]) >= config.mins(tuple(end)):
        return True
    if p.get("range_gate") and (ctx.get("day") or {}).get("range_on"):
        return True
    gl = book.ctl.get("gap_last") if p.get("pb_gap_block_s") else None
    return bool(gl and gl["e"] > ctx["now_s"] - 2700)


def evaluate_pullback(book, ctx):
    """D-134 (council 7, C06): buy only the 50-78 % pullback of a >= pb_min_range impulse of the 45-min spot window, once
    per impulse; stop at the impulse origin, target one impulse beyond its extreme (see _spot_trail_exit). The window is
    ctx["pb"] from engine_main (apex/engine/impulse.py)."""
    p = book.p
    sp, v = ctx.get("spot"), ctx.get("pb") or {}
    age = ctx.get("spot_age")
    if age is not None and age > config.SPOT_STALE_S:
        return False, f"spot quote {age:.0f} s old (limit {config.SPOT_STALE_S:.0f} s)"
    end = p.get("pb_entry_end")
    if end and config.hm(ctx["now_dt"]) >= config.mins(tuple(end)):
        return False, "pullback book: no new entries after %02d:%02d" % tuple(end)
    dv = ctx.get("day") or {}
    if p.get("range_gate") and dv.get("range_on"):          # D-141 (council 9 T04): the trend is over; no trend entries
        # Many variants format the same range timestamp and prices. Only
        # reuse immutable inputs from this step, after the per-book gate.
        cache = ctx.get("_step_cache") if type(ctx) is dict else None
        if type(cache) is dict and type(dv) is dict and type(config.IST) is timezone:
            since, low, high = dv.get("range_since"), dv.get("lo"), dv.get("hi")
            if type(since) is type(low) is type(high) is float:
                prior = cache.get("range_reason")
                if (prior and prior[0] is since and prior[1] is low and prior[2] is high
                        and prior[3] is config.IST):
                    return False, prior[4]
            else:
                cache = None
        else:
            cache = None
        text = (f"range mode since {_hhmm(dv.get('range_since'))}: day {dv.get('lo') or 0:.0f}-{dv.get('hi') or 0:.0f} "
                f"gave back 61.8 % — waiting for a new day high or low")
        if cache is not None:
            cache["range_reason"] = since, low, high, config.IST, text
        return False, text
    if sp is None or not v.get("ok"):
        return False, "45-min spot window warming"
    rng, d = v["rng"], v["d"]
    if rng < p["pb_min_range"]:
        return False, f"no impulse: 45-min range {rng:.0f} pts < {p['pb_min_range']:.0f}"
    if not d or v.get("pbx") is None:
        return False, "no impulse direction yet"
    hi, lo = v["hi"], v["lo"]
    origin, ext_px = (lo, hi) if d > 0 else (hi, lo)
    side = "CE" if d > 0 else "PE"
    if ctx["now_s"] - v["ext_t"] < p.get("pb_min_age_s", 0):
        return False, f"{side} impulse {rng:.0f} pts still extending (extreme {ext_px:.1f})"
    gl = book.ctl.get("gap_last") if p.get("pb_gap_block_s") else None
    if gl and gl["e"] > ctx["now_s"] - 2700:           # 28 Oct (team 01): the 45-min window held a data gap
        return False, f"{side} impulse measured across a {gl['e'] - gl['s']:.0f}-s data gap; not traded"
    mi = p.get("pb_min_impulse_s") or 0
    if mi > 0:                                         # 28 Oct (team 05): fast spikes reverse; slow impulses continue
        t0 = v.get("t_lo") if d > 0 else v.get("t_hi")
        if t0 is not None and v["ext_t"] - t0 < mi:
            return False, f"{side} impulse took {(v['ext_t'] - t0) / 60:.0f} min (< {mi / 60:.0f}); a spike, not traded"
    key = [d, round(float(v["ext_t"]), 1)]
    if book.ctl.get("pb_done") == key:
        return False, f"{side} impulse to {ext_px:.1f} already traded; waiting for a new impulse"
    f = (ext_px - sp) * d / rng
    fmax = (ext_px - v["pbx"]) * d / rng
    z0, z1 = p["pb_zone_lo"], p["pb_zone_hi"]
    if fmax > z1 + p.get("pb_zone_slack", 0.0):
        return False, f"{side} impulse spent: the pullback reached {100 * fmax:.0f} % (> {100 * z1:.0f} %)"
    if not (z0 <= f <= z1):
        # Reuse only the formatted explanation, never a gate or a setup.
        # Match the source floats by identity (preserving signed zeros).
        # Positive zone limits may be equal but separate after a restore.
        cache = ctx.get("_step_cache") if type(ctx) is dict else None
        if (type(cache) is dict and type(d) is int
                and type(sp) is type(rng) is type(origin) is type(ext_px) is type(z0) is type(z1) is float
                and z0 > 0 and z1 > 0):
            prior = cache.get("pullback_reason")
            if (prior and prior[0] is sp and prior[1] is rng and prior[2] is origin and prior[3] is ext_px
                    and prior[4] == z0 and prior[5] == z1 and prior[6] == d):
                return False, prior[7]
        else:
            cache = None
        text = (f"{side} impulse {rng:.0f} pts ({origin:.1f} -> {ext_px:.1f}): waiting for a pullback into "
                f"{100 * z0:.0f}-{100 * z1:.0f} % (now {100 * f:.0f} %)")
        if cache is not None:
            cache["pullback_reason"] = sp, rng, origin, ext_px, z0, z1, d, text
        return False, text
    book.ctl["pb_done"] = key
    book.ctl["pb_trade"] = {"d": d, "origin": origin, "ext_px": ext_px, "rng": rng, "pbx": v["pbx"], "f": round(f, 3)}
    book.ctl.update({"dir": d, "fire_id": -(SPOT_ID0 + int(ctx["now_s"])), "ep_type": "SPOT-PULLBACK",
                     "trig_str": round(rng, 1), "trig_unit": "pt impulse"})
    return True, (f"{side}: {rng:.0f}-pt impulse {origin:.1f} -> {ext_px:.1f} pulled back {100 * f:.0f} % to {sp:.1f}; "
                  f"stop {origin:.1f}, target {ext_px + d * p['pb_ext'] * rng:.1f}")


def _hhmm(t):
    try:
        from datetime import datetime as _dt
        return _dt.fromtimestamp(float(t), config.IST).strftime("%H:%M")
    except Exception:
        return "?"


def evaluate_orb(book, ctx):
    """D-141 (council 9 T08; ideas from Crabel's ORB, OpenAlgo's 09:15 Nifty ORB, Zarattini's ORB, CPR/pivot booking):
    the opening range is 09:15 to 09:15 + OR_WINDOW_S; the first break above it buys a CE, below it a PE; one trade per
    direction; stop when spot crosses back through the opposite edge; book at the first classic level >= orb_gap beyond the
    entry (see _spot_trail_exit). Entries end at pb_entry_end."""
    p = book.p
    sp, dv = ctx.get("spot"), ctx.get("day") or {}
    age = ctx.get("spot_age")
    if age is not None and age > config.SPOT_STALE_S:
        return False, f"spot quote {age:.0f} s old (limit {config.SPOT_STALE_S:.0f} s)"
    end = p.get("pb_entry_end")
    if end and config.hm(ctx["now_dt"]) >= config.mins(tuple(end)):
        return False, "ORB: no new entries after %02d:%02d" % tuple(end)
    hi, lo = dv.get("or_hi"), dv.get("or_lo")
    if sp is None or hi is None or not dv.get("or_done"):
        return False, "opening range forming (09:15-%s)" % _hhmm((dv.get("t0") or 0) + config.OR_WINDOW_S)
    d = 1 if sp > hi else (-1 if sp < lo else 0)
    if not d:
        return False, f"spot {sp:.1f} inside the opening range {lo:.1f}-{hi:.1f}"
    done = book.ctl.setdefault("orb_done", [])
    if d in done:
        return False, f"ORB {'CE' if d > 0 else 'PE'} already taken today"
    done.append(d)
    book.ctl["orb_trade"] = {"d": d, "stop": lo if d > 0 else hi, "or_hi": hi, "or_lo": lo}
    book.ctl.update({"dir": d, "fire_id": -(SPOT_ID0 + int(ctx["now_s"])), "ep_type": "ORB"})
    return True, f"spot {sp:.1f} broke the opening range {'high' if d > 0 else 'low'} {hi if d > 0 else lo:.1f}"


def _level_book_exit(book, ctx, pos):
    """D-141 (council 9 T02/T10): book when the trade stalls at a level it cannot break. Levels ahead are fixed at entry
    (pos["lv_ahead"]). If the best spot came within lvl_near of the next level without going beyond it by more than lvl_brk,
    and spot has since given back lvl_rej from the best, BOOK."""
    p, sp, d = book.p, ctx.get("spot"), pos["dir"]
    best = pos.get("best_spot")
    if sp is None or best is None:
        return None
    for lv, lab in pos.get("lv_ahead") or []:
        g = (best - lv) * d                   # > 0: the best went beyond the level
        if -p.get("lvl_near", 5.0) <= g <= p.get("lvl_brk", 5.0):
            if (best - sp) * d >= p.get("lvl_rej", 10.0):
                return f"BOOK at {lab} {lv:.1f} (best {best:.1f} could not break it)"
            return None
        if g < -p.get("lvl_near", 5.0):
            return None                        # the next level is not reached yet; nothing beyond it matters
    return None


def _hist_at(h, t):
    """The newest (t, iv, tbq) sample at or before t, or None."""
    best = None
    for s in h:
        if s[0] <= t:
            best = s
        else:
            break
    return best


def lag_cheapness(ctx, o, anchor_s=60):
    """CHEAPNESS spec A7: % by which the option's ASK is below what the forward's move since `anchor_s` ago already
    justifies: V = mid0 + delta0 dF + 1/2 gamma0 dF^2 + theta0 dt/60. None when the history is missing."""
    oh = ctx.get("ohist") or {}
    h, fw = oh.get(o.get("id")), oh.get("fwd")
    ask = o.get("ask")
    if not h or not fw or not ask or (o.get("age") or 0) > config.EXIT_QUOTE_STALE_S:
        return None
    now = ctx["now_s"]
    s0, f0 = _hist_at(h, now - anchor_s), _hist_at(fw, now - anchor_s)
    if s0 is None or f0 is None or len(s0) < 7 or now - s0[0] > anchor_s + 5 or now - f0[0] > anchor_s + 5:
        return None
    mid0, d0, g0, th0 = s0[3], s0[4], s0[5], s0[6]
    if not mid0 or d0 is None or g0 is None or th0 is None:
        return None
    dF = fw[-1][1] - f0[1]
    v = mid0 + d0 * dF + 0.5 * g0 * dF * dF + th0 * (now - s0[0]) / 60.0
    return 100.0 * (v - ask) / ask


def cheap_strike(book, ctx, opt):
    """R4-01: among same-side, same-expiry strikes from ATM to 2 ITM with |delta| >= 0.52 (plus the band's pick),
    switch to the one with the highest lag cheapness when it beats the band's pick. Returns (opt, note)."""
    p = book.p
    if p.get("cheap_dte0_only") and ctx["now_dt"].date().isoformat() != ctx["w0"]:
        return opt, ""
    spot = ctx.get("spot") or ctx.get("fut")
    if not spot:
        return opt, ""
    rr, ex = opt["rr"], opt["expiry"]
    side = [o for o in ctx["options"] if o.get("rr") == rr and o.get("expiry") == ex and o.get("ask")]
    if not side:
        return opt, ""
    ks = sorted({o["strike"] for o in side})
    atm = min(ks, key=lambda k: abs(k - spot))
    i = ks.index(atm)
    elig_k = ks[max(0, i - 2): i + 1] if rr == "CE" else ks[i: i + 3]
    cands = [o for o in side if (o["strike"] in elig_k and abs(o.get("delta") or 0) >= 0.52) or o["id"] == opt["id"]]
    a = p.get("cheap_anchor_s", 60)
    base = lag_cheapness(ctx, opt, a)
    if base is None:
        return opt, ""
    best, bl = opt, base
    for o in cands:
        lg = lag_cheapness(ctx, o, a)
        if lg is not None and lg > bl:
            best, bl = o, lg
    if best is opt:
        return opt, ""
    return best, f"cheaper strike {best['strike']:.0f} (lag {bl:+.1f} % vs {opt['strike']:.0f} {base:+.1f} %)"


def flow_veto(book, ctx, opt):
    """28 Oct night (round 2). A skip reason for the chosen contract, or "". Needs ctx["ohist"]: id -> deque of
    (t, iv, tbq) at 1 Hz, fed by the engine.
    iv_fall_rel15 (R2-03): the contract's IV fell by this % (relative) or more over the last 15 min -> skip.
    skip_bid_pile (R2-06): the contract's total bid qty rose by bid_pile_max (fraction) or more in the last
    bid_pile_lookback_s s -> skip (a late chase, not fuel)."""
    p = book.p
    h = (ctx.get("ohist") or {}).get(opt.get("id"))
    if not h:
        if p.get("req_move_veto") or p.get("entry_hi5_veto_pct"):
            h = [(ctx["now_s"], None, None, None)]
        else:
            return ""
    now = ctx["now_s"]
    cur = h[-1]
    lim = p.get("iv_fall_rel15")
    if lim is not None and cur[1]:
        old = _hist_at(h, now - 900)
        if old is not None and old[1] and now - old[0] <= 960:
            r = 100.0 * (cur[1] / old[1] - 1.0)
            if r <= lim:
                return f"{opt['strike']:.0f} {opt['rr']}: IV {r:+.1f} % in 15 min (<= {lim:+.1f} %); not bought"
    hp = p.get("entry_hi5_veto_pct")
    if hp and book.ctl.get("ep_type") in ("SPOT-PULLBACK", "SPOT-RETEST") and len(cur) > 3 and cur[3]:
        mids = [s[3] for s in h if s[0] >= now - 300 and len(s) > 3 and s[3]]
        if h[0][0] <= now - 240 and mids:           # R3-01: the pullback did not make the option cheaper
            hi = max(mids)
            if cur[3] >= hi * (1 - hp / 100.0):
                return (f"{opt['strike']:.0f} {opt['rr']}: premium {cur[3]:.1f} within {hp:.0f} % of its 5-min high "
                        f"{hi:.1f}; not cheap, not bought")
    if p.get("req_move_veto"):
        sp = [s[1] for s in (ctx.get("ohist") or {}).get("spot", ()) if s[0] >= now - 900]
        sh = (ctx.get("ohist") or {}).get("spot")
        ask = opt.get("ask") or opt.get("ltp")
        dl, gm, th = opt.get("delta"), opt.get("gamma"), opt.get("theta_min")
        if sh and sh[0][0] <= now - 840 and len(sp) >= 60 and ask and dl and gm is not None and th is not None:
            need = 0.10 * ask - th * 15.0                 # R3-03 / PCE 11.3: +10 % of the ask in 15 min, after theta
            a, b = 0.5 * max(gm, 0.0), abs(dl)
            req = (-b + (b * b + 4 * a * need) ** 0.5) / (2 * a) if a > 0 else need / max(b, 1e-6)
            rng = max(sp) - min(sp)
            if req > p.get("req_move_k", 1.0) * max(rng, 1.0):
                return (f"{opt['strike']:.0f} {opt['rr']}: +10 % needs {req:.0f} pts in 15 min, the last 15 min "
                        f"moved {rng:.0f}; not bought")
    if p.get("skip_bid_pile") and cur[2]:
        lb = p.get("bid_pile_lookback_s", 30)
        old = _hist_at(h, now - lb)
        if old is not None and old[2] and now - old[0] <= lb + 5:
            g = cur[2] / old[2] - 1.0
            if g >= p.get("bid_pile_max", 0.007):
                return f"{opt['strike']:.0f} {opt['rr']}: bid qty +{100 * g:.1f} % in {lb:.0f} s (a late chase); not bought"
    return ""


def buyer_edge_gate(book, ctx, opt):
    """27 Oct (6-day study, docs/18_BUYER_EDGE.md): THETA IS THE RENT FOR GAMMA. A long option earns about
    0.5 x gamma x (spot move)^2 and pays |theta| every minute. Over the next minutes Nifty's movement is best
    forecast by its own recent movement, so the option is worth buying only when
        ratio = 0.5 x gamma x v_min30 / |theta_min|   >=   gt_min
    where v_min30 is spot's realised variance per minute over the last 30 min (edge snapshot). Below that the
    trade needs a large directional move just to stand still. Evidence (104 real entries, 19-27 Oct): ratio >= 0.5
    kept 69 entries at +3.5 % mean under the bracket exit (leave-one-day-out >= +3.0 %), the rest lost; the
    ATM-straddle study over every 2 minutes of the 6 days agrees in sign. Returns a reason to skip, or ''."""
    gmin = book.p.get("gt_min") or 0.0
    if gmin <= 0:
        return ""
    v = (ctx.get("edge") or {}).get("v_min30")
    g, th = opt.get("gamma"), opt.get("theta_min")
    if v is None or not g or not th:
        return "buyer edge: realised-vol history or greeks not ready"
    ratio = 0.5 * float(g) * float(v) / abs(float(th))
    book.ctl["gt_ratio"] = round(ratio, 3)
    if ratio < gmin:
        return (f"buyer edge: gamma pays {ratio:.2f} x the theta rent (needs {gmin:.2f}) — "
                f"Nifty is moving {float(v) ** 0.5:.1f} pts/min, too little for this premium")
    return ""


def _premium_book_exit(book, pos, px, o):
    """D-141 (council 9 T06): a fixed premium target / stop (prem_tgt / prem_stop %), on fresh prints only."""
    p = book.p
    if px is None or not pos.get("entry") or (o or {}).get("age") is None or o["age"] > config.EXIT_QUOTE_STALE_S:
        return None
    r = 100.0 * (px / pos["entry"] - 1.0)
    if r >= p["prem_tgt"]:
        return f"TARGET (premium +{r:.1f} %)"
    if r <= -p["prem_stop"]:
        return f"STOP (premium {r:.1f} %)"
    return None


def reentry_check(book, ctx, d, opt):
    """27 Oct (owner): "when we get trailed hard, we may re-enter but at cheaper prices. We may also enter the next OTM
    strike, which is about to become ATM, at a cheaper price. If the second trigger comes within 10 minutes of the
    trailing exit, it had better be stronger than the previous one."
    After a TRAIL / LOCK exit, a setup in the SAME direction within reentry_cheap_s:
      * within reentry_fast_s it must be stronger than the trailed trade's trigger (a bigger impulse for a pullback,
        a longer run beyond the level for a retest), else it is skipped;
      * the premium must be below the exit price: the chosen contract if it is, else the next OTM strike if that is,
        else the setup is skipped.
    Returns (option or None, reason)."""
    p, re_ = book.p, book.ctl.get("reentry")
    if not p.get("reentry") or not re_ or re_.get("d") != d or not opt:
        return opt, ""
    dt = ctx["now_s"] - re_["t"]
    trailed = re_.get("trail", True)
    fast = p.get("reentry_fast_s") or 600
    if dt > (p.get("reentry_cheap_s") or 1800) or (not trailed and dt >= fast):
        book.ctl.pop("reentry", None)
        return opt, ""
    if dt < fast:
        s0, s1 = re_.get("str"), book.ctl.get("trig_str")
        if s0 is not None and (s1 is None or s1 <= s0):
            what = "trailing" if trailed else (re_.get("why") or "last").lower()
            return None, (f"re-entry {dt / 60:.1f} min after the {re_['time']} {what} exit needs a stronger trigger: "
                          f"{s1 if s1 is not None else '?'} vs {s0} {re_.get('unit') or ''}".rstrip())
    if not trailed:
        return opt, ""                                # stronger, after a non-trailing exit: no price rule
    cap = float(re_["exit_px"])
    if opt.get("ltp") and opt["ltp"] < cap:
        return opt, ""
    k = int(round(float(opt["strike"]))) + d * config.STRIKE_STEP              # one strike further out of the money
    o2 = (ctx.get("by_key") or {}).get(f"NIFTY|OPT|{opt['expiry']}|{k}|{opt['rr']}")
    if o2 and o2.get("ltp") and o2.get("age", 99) < 15 and config.MIN_PREMIUM <= o2["ltp"] < cap:
        return dict(o2, _reentry_otm=True), ""
    return None, (f"re-entry must be cheaper than the {cap:.2f} exit: {opt['strike']:.0f} {opt['rr']} is "
                  f"{opt.get('ltp') or 0:.2f}" + (f", {k} {opt['rr']} {o2['ltp']:.2f}" if o2 and o2.get("ltp") else ""))


_GT_PRICE = operator.itemgetter(1)
_GT_BUF = {}          # (book, t_in) -> [(t, px)]: the smoothing window of the gain trail (rebuilt after a restart)


def _hard_stop_gain_trail(book, ctx, pos, px, o):
    """27 Oct (owner: "giving away way too much from the peak"). Two premium exits on top of the spot book's own:
    prem_hard_stop  out when the premium is this % under entry (the impulse-origin stop had let losers run to -27 %)
    gt_arm_pct / gt_keep / gt_smooth_s   once the premium's gt_smooth_s-second average has gained gt_arm_pct, out when
                    that average falls back to gt_keep of its best gain. The average, not the last print: on recorded
                    prices a trail on raw prints fired on one-second noise and cut the +70 % runners.
    Fresh prints only. Returns a reason or None."""
    p = book.p
    hs, arm = p.get("prem_hard_stop") or 0.0, p.get("gt_arm_pct") or 0.0
    if (hs <= 0 and arm <= 0) or px is None or not pos.get("entry"):
        return None
    age = (o or {}).get("age")
    if age is None or age > config.EXIT_QUOTE_STALE_S:
        return None
    r = 100.0 * (px / pos["entry"] - 1.0)
    if hs > 0 and r <= -hs:
        return f"STOP (premium {r:.1f} %, hard stop -{hs:.0f} %)"
    ts = p.get("ts_min_s") or 0                       # 28 Oct (team 06): never got going -> out
    if ts > 0:
        pos["ts_best"] = max(pos.get("ts_best") or -1e9, r)
        if ctx["now_s"] - pos["t_in"] >= ts and pos["ts_best"] < (p.get("ts_prog_pct") or 2.0):
            return f"TIME (no progress: best {pos['ts_best']:+.1f} % in {ts / 60:.0f} min)"
    if arm <= 0:
        return None
    w = float(p.get("gt_smooth_s") or 30.0)
    now = ctx["now_s"]
    gid = getattr(book, "gt_id", None) or book.name    # 7 Nov: a counterfactual copy (missed.py) has its own window
    k = (gid, id(pos), pos["t_in"])                  # this very position (a new trade is a new dict)
    buf = _GT_BUF.get(k)
    if buf is None:
        for old in [x for x in _GT_BUF if x[0] == gid]:
            del _GT_BUF[old]                          # one open position per book: drop the last trade's window
        buf = _GT_BUF[k] = []
    buf.append((now, px))
    while buf and buf[0][0] < now - w:
        buf.pop(0)
    # Keep Python's sum, order and fresh window on every call. The C
    # item getter avoids a generator resume for each retained quote.
    g = 100.0 * (sum(map(_GT_PRICE, buf)) / len(buf) / pos["entry"] - 1.0)
    pk_raw = pos.get("gt_peak_raw")
    if pk_raw is None:
        pk_raw = float(pos.get("gt_peak") or 0.0)
    if g > pk_raw + 1e-4:
        pos["gt_peak_raw"] = g
        pos["gt_peak"] = round(g, 2)
        pos["gt_peak_t"] = now
        pk = g
    else:
        pk = pk_raw
        if "gt_peak" not in pos:
            pos["gt_peak"] = round(pk_raw, 2)
        if "gt_peak_t" not in pos:
            pos["gt_peak_t"] = now

    cand_floor = None
    cand_kind = None

    # Early Cushion / Dynamic Scratch Arm (docs/79: multi-tier breakeven)
    be_early = p.get("be_early_arm_pct") or 0.0
    be_early_floor = (p.get("be_early_floor_pct") if p.get("be_early_floor_pct") is not None else 0.5)
    if be_early > 0 and pk >= be_early:
        cand_floor = be_early_floor
        cand_kind = "EARLY_CUSHION"

    be = p.get("be_arm_pct") or 0.0                   # 27 Oct night: a trade that was well up must not become a loss
    be_floor = (p.get("be_floor_pct") if p.get("be_floor_pct") is not None else 2.0)
    if be > 0 and pk >= be:
        if cand_floor is None or be_floor > cand_floor:
            cand_floor = be_floor
            cand_kind = "BREAKEVEN"
        ft_pct = p.get("fast_thrust_pct")
        if ft_pct and pk >= (p.get("fast_thrust_arm") or 10.0) and (now - pos.get("t_in", now)) <= (p.get("fast_thrust_s") or 60.0):
            cand_floor = max(cand_floor, float(ft_pct))

    stall_s = p.get("stall_time_s") or 0
    stall_lock = p.get("stall_lock_pct") or 0.0
    if stall_s > 0 and stall_lock > 0 and pk >= (be if be > 0 else 8.0):
        if now - pos.get("gt_peak_t", now) >= stall_s:
            st_fl = pk * stall_lock
            if cand_floor is None or st_fl > cand_floor:
                cand_floor = st_fl
                cand_kind = "STALL_LOCK"

    keep = p.get("gt_keep") or 0.8
    if pk >= arm:
        tr_fl = pk * keep
        if cand_floor is None or tr_fl > cand_floor:
            cand_floor = tr_fl
            cand_kind = "TRAIL"

    # 21 Nov 50-Agent Council: Big Runner Ratchet (lock >= 70% of peak when peak >= 25%)
    runner_arm = p.get("runner_arm_pct", 25.0)
    runner_keep = p.get("runner_keep_pct", 0.70)
    if pk >= runner_arm:
        rn_fl = pk * runner_keep
        if cand_floor is None or rn_fl > cand_floor:
            cand_floor = rn_fl
            cand_kind = "RUNNER_LOCK"

    # Monotonic ratchet: earned floor never decreases during a position
    if cand_floor is not None:
        earned = pos.get("earned_floor_pct")
        if earned is None or cand_floor > earned:
            pos["earned_floor_pct"] = cand_floor
            pos["earned_floor_kind"] = cand_kind
            pos["earned_floor_peak"] = round(pk, 2)

    if pos.get("earned_floor_pct") is not None and g <= pos["earned_floor_pct"]:
        kind = pos.get("earned_floor_kind") or "TRAIL"
        pk_disp = pos.get("earned_floor_peak", round(pk, 2))
        if kind == "EARLY_CUSHION":
            return f"EARLY_CUSHION (was {pk_disp:+.1f} %, now {g:+.1f} %, {w:.0f}-s average)"
        elif kind == "BREAKEVEN":
            return f"BREAKEVEN (was {pk_disp:+.1f} %, now {g:+.1f} %, {w:.0f}-s average)"
        elif kind == "STALL_LOCK":
            stall_dur = int(now - pos.get("gt_peak_t", now))
            return f"STALL_LOCK (kept {g:+.1f} % of a {pk_disp:+.1f} % peak gain after {stall_dur} s stall, {w:.0f}-s average)"
        elif kind == "TRAIL":
            return f"TRAIL (kept {g:+.1f} % of a {pk_disp:+.1f} % peak gain, {w:.0f}-s average)"
        elif kind == "RUNNER_LOCK":
            return f"RUNNER_LOCK (kept {g:+.1f} % of a {pk_disp:+.1f} % peak runner, {w:.0f}-s average)"
        return f"{kind} (kept {g:+.1f} %)"
    return None


def evaluate_fade_switch(book, ctx):
    """D-121 (council 4, m14 P1): |15-s move on the futures mid| >= imp_pts. If the futures' last-15-min
    high-low range >= range_follow, follow the move; otherwise fade it. No episode chain, no regime gate."""
    p = book.p
    r15 = (ctx.get("domino") or {}).get("r15")
    rng = ctx.get("range15")
    if r15 is None or rng is None:
        return False, "15-min range warming"
    if abs(r15) < p["imp_pts"]:
        return False, f"15-s move {r15:+.1f} < {p['imp_pts']:.0f} pts"
    s = 1 if r15 > 0 else -1
    follow = rng >= p["range_follow"]
    d = s if follow else -s
    book.ctl.update({"dir": d, "fire_id": -(FADE_ID0 + int(ctx["now_s"])),
                     "ep_type": "FOLLOW" if follow else "FADE"})
    return True, (f"15-s move {r15:+.1f}, 15-min range {rng:.0f} {'>=' if follow else '<'} "
                  f"{p['range_follow']:.0f}: {'follow' if follow else 'fade'} -> {'CE' if d > 0 else 'PE'}")


GEN_ID0 = 5 * 10 ** 10           # 9 Nov: second-generation books' fire ids (apex/engine/gen2.py), clear of the rest


def _gen_src(ctx, name):
    """10 Nov (docs/38 section 7): the signal engine a book reads. The third batch (S01, S03) lives in gen3; gen2 stays
    frozen at its own version."""
    if name in _pd.NAMES:                                 # 10 Nov (docs/41): the prediction-driven shadows
        return ctx.get("pred")
    return ctx.get("gen3") if name in _g3.NAMES else ctx.get("gen2")


def evaluate_gen(book, ctx):
    """9 Nov (docs/36, docs/37): a second-generation shadow book. The signal comes from apex/engine/gen2.py (flow
    response, impact relaxation, leadership transfer, or one of their controls), never from another book's trigger.
    One entry per signal id; the bracket and the thesis stop travel with the signal."""
    name = book.p["gen"]
    g = _gen_src(ctx, name)
    if g is None:
        return False, "second-generation signals are off"
    sg = g.sig.get(name)
    if not sg or not (0.0 <= ctx["now_s"] - sg["t"] < 1.5):
        return False, g.why.get(name) or "no setup"
    fid = -(GEN_ID0 + sg["id"])
    if fid in book.fired_episodes:
        return False, "this signal is already traded"
    book.ctl.update({"dir": sg["dir"], "fire_id": fid, "ep_type": sg["ep"]})
    if name in config.PRED_BOOKS and sg.get("strike") is not None:
        # 11 Nov (docs/46 finding 1): a signal is actionable only while the forecaster still has a CURRENT forecast for
        # its exact contract. Stale quotes, a feed gap or a missing forecast since the signal cancel it.
        gnow = getattr(g, "now", None)
        if gnow is None or ctx["now_s"] - gnow > 1.5 or g.edge_of(sg["strike"], sg["rr"]) is None:
            why = g.why_none(sg["strike"], sg["rr"]) if hasattr(g, "why_none") else None
            return False, f"signal dropped: no current forecast for its contract ({why or 'the forecaster has not updated'})"
    if name in config.PRED_BOOKS and sg.get("strike") is not None:   # 11 Nov (docs/42 A): buy the contract that was scored
        book.ctl["want"] = (float(sg["strike"]), "CE" if sg.get("rr") == 0 else "PE", sg.get("forecast_id"),
                            sg.get("expiry"), sg.get("id"))
    else:
        book.ctl.pop("want", None)
    return True, sg["why"]


def gen_bracket(book, ctx, episode):
    """The signal's own bracket and thesis parameters for a position. 10 Nov (docs/38 O4): called AT THE FILL, so the
    position carries them from its first second and a restart cannot lose them. A signal that is no longer known
    (none of today's cases; a position from a file written before 10 Nov) gets the book's default bracket."""
    p = book.p
    g = _gen_src(ctx, p["gen"])
    sg = None
    try:
        sg = g.fired.get((p["gen"], -int(episode or 0) - GEN_ID0)) if g is not None else None
    except (TypeError, ValueError):
        sg = None
    if sg:
        gx = {k: sg.get(k) for k in ("tp", "sl", "hold", "stop_px", "i_sign", "i_peak", "lead")}
        if sg.get("tp_prem"):                             # 10 Nov (docs/41): a bracket on the premium itself
            gx["tp_prem"], gx["sl_prem"] = sg["tp_prem"], sg["sl_prem"]
        return gx
    return {"tp": p["tp_pts"], "sl": p["sl_pts"], "hold": p["max_hold_s"]}


def _gen_exit(book, ctx, pos, fut):
    """The second-generation exit: the signal's own target / stop in futures points, its thesis stop (a price level),
    the model's thesis-void (impact rebuilding, leadership fragmenting), then its clock. The bracket is on the
    position since the fill (pos["gx"]); the model exit speaks only when the model is ready (Gen2.ready)."""
    p = book.p
    g = _gen_src(ctx, p["gen"])
    gx = pos.get("gx")
    if gx is None:
        gx = pos["gx"] = gen_bracket(book, ctx, pos.get("episode"))
    m = (fut - pos["fut_in"]) * pos["dir"]
    if m >= gx["tp"]:
        return "TARGET"
    if m <= -gx["sl"]:
        return "STOP"
    if gx.get("stop_px") is not None and (fut - gx["stop_px"]) * pos["dir"] <= 0:
        return "THESIS (price beyond the zone the signal rested on)"
    if gx.get("tp_prem"):                                 # 10 Nov (docs/41): the forecast's own barriers, on the bid
        o = (ctx.get("by_key") or {}).get(pos.get("key")) or {}
        b = o.get("bid")
        ag = o.get("age")                                 # 11 Nov (docs/42 G): an age of exactly 0 is a fresh quote
        if b and pos.get("entry") and ag is not None and ag < 15:
            r = b / pos["entry"] - 1.0
            if r >= gx["tp_prem"]:
                return "TARGET (premium)"
            if r <= -gx["sl_prem"]:
                return "STOP (premium)"
        near = pos.get("expiry") == ctx.get("w0")         # the forecaster covers the near week only
        gx = dict(gx, strike=pos.get("strike") if near else None, rr=0 if pos.get("rr") == "CE" else 1)
    if g is not None:
        v = g.void(p["gen"], gx, pos["dir"])
        if v:
            return v
    if ctx["now_s"] - pos["t_in"] >= gx["hold"]:
        return "HOLD-LIMIT"
    return None


def _bracket_exit(book, ctx, pos, fut):
    """D-121 exit: +tp_pts / -sl_pts on the futures mid, or max_hold_s."""
    p = book.p
    m = (fut - pos["fut_in"]) * pos["dir"]
    if m >= p["tp_pts"]:
        return "TARGET"
    if m <= -p["sl_pts"]:
        return "STOP"
    if ctx["now_s"] - pos["t_in"] >= p["max_hold_s"]:
        return "HOLD-LIMIT"
    return None


def _premium_lock_exit(book, ctx, pos, px, o):
    """D-127 (owner): once the premium is lock_pct over entry the lock arms; from then on exit if the premium falls
    lock_trail_pct from its best. Tracked on fresh prints only. Returns a reason or None."""
    p = book.p
    P, R = p.get("lock_pct") or 0.0, p.get("lock_trail_pct") or 0.0
    if P <= 0 or R <= 0 or px is None or not pos.get("entry"):
        return None
    age = (o or {}).get("age")
    if age is None or age > config.EXIT_QUOTE_STALE_S:
        return None                                   # a stale print neither raises the best nor fires the lock
    best = max(pos.get("best_prem") or pos["entry"], px)
    pos["best_prem"] = best
    ret = 100.0 * (px / pos["entry"] - 1.0)
    pos["lock_ret_pct"] = round(ret, 2)
    if not pos.get("lock_armed") and ret >= P:
        pos["lock_armed"] = True
        pos["lock_armed_at"] = ctx["now_dt"].strftime("%H:%M:%S")
        pos["lock_armed_px"] = px
    if not pos.get("lock_armed"):
        pos["lock_floor"] = None
        return None
    floor = round(best * (1.0 - R / 100.0), 2)
    pos["lock_floor"] = floor
    if px <= floor:
        return f"LOCK ({px:.2f} fell {100.0 * (1 - px / best):.1f} % from best {best:.2f}; armed {P:+.0f} % at {pos['lock_armed_at']})"
    return None


def _spot_trail_exit(book, ctx, pos):
    """D-116 exit: trail spot_trail points behind the best SPOT since entry (also the initial stop)."""
    sp = ctx.get("spot")
    if sp is None:
        return None
    d = pos["dir"]
    pos.setdefault("spot_in", sp)
    best = pos.get("best_spot", pos["spot_in"])
    nb = max(best, sp) if d > 0 else min(best, sp)
    if nb != pos.get("best_spot"):
        pos["best_spot_t"] = ctx["now_s"]            # council 5: when the best was set (stall timer for the panel)
    best = nb
    pos["best_spot"] = best
    ob = pos.get("orb")
    if ob:                                           # D-141: ORB — stop back through the opposite edge, book at a level
        pos["stop_spot"] = ob["stop"]
        if (sp - ob["stop"]) * d <= 0:
            return "STOP (back through the opening range %.1f)" % ob["stop"]
        tgt = next(((lv, lab) for lv, lab in (pos.get("lv_ahead") or [])
                    if (lv - pos["spot_in"]) * d >= book.p.get("orb_gap", 15.0)), None)
        if tgt:
            pos["target_spot"] = tgt[0]
            if (sp - tgt[0]) * d >= 0:
                return "BOOK at %s %.1f" % (tgt[1], tgt[0])
        return None
    pb = pos.get("pb")
    if pb:                                           # D-134: structural exit of the pullback book
        stop = pb["origin"]
        tgt = pb["ext_px"] + d * book.p.get("pb_ext", 1.0) * pb["rng"]
        pos["stop_spot"], pos["target_spot"] = stop, tgt
        if (sp - stop) * d <= 0:
            return "STOP (impulse origin %.1f)" % stop
        if (sp - tgt) * d >= 0:
            return "TARGET (%.1f)" % tgt
        return None
    pos["stop_spot"] = best - d * book.p["spot_trail"]
    if (best - sp) * d >= book.p["spot_trail"]:
        return "TRAIL" if (best - pos["spot_in"]) * d > 0 else "STOP"
    return None


def base_gate(book, ctx, d):
    """D-112 (owner-approved plan, 19 Oct): standing gates for every non-control book except RAW, judged in
    the direction THIS book would trade (a straddle-spike leg has its own direction). Returns a reason
    or ''. The learning loop's gates are separate and add to these."""
    if book.name in config.CONTROLS or book.name == "RAW":
        return ""
    if "regime" in config.BASE_GATES:
        rg = ctx.get("regime") or {}
        st, rd = rg.get("state"), rg.get("dir")
        if st is None:
            return "gate regime: no regime reading yet"
        if st in config.REGIME_BLOCK:
            return f"gate regime: {rg.get('text') or st.lower()}"
        if st in ("DIRECTIONAL", "BREAKOUT") and rd and rd != d:
            return f"gate regime: {rg.get('text') or st.lower()} — the other way"
    return ""


def entry_clock(now, w0):
    """Session facts shared by all paper variants on this engine step."""
    minute = config.hm(now)
    return (now, w0, config.mins(config.SUPPRESS_UNTIL) <= minute < config.mins(config.last_entry(now)),
            now.date().isoformat() == w0, minute)


def _daily_brake(book, ctx):
    """D-113 / D-117 (council 4): the reason this book may not enter now, or ''.
    * KILL file present (data/KILL): no new entries in any book (exits keep running);
    * down DAILY_LOSS_STOP_PCT or more on the day's capital: no more entries today;
    * LOSS_STREAK_N consecutive losses: stopped for the day (D-117; was a 15-min pause, which
      sent the book straight back into the same chop — m11);
    * MAX_ENTRIES_PER_DAY entries taken: no more today (D-117);
    * expiry day: no entries after EXPIRY_ENTRY_END (D-117; the 0DTE edge on 19 Oct was the morning only).
    Control books are exempt from all but the kill switch; a book can opt out with its own flags
    (the spot-breakout books measure their own rule: no streak stop, no entry cap)."""
    kill = ctx.get("kill")
    if kill is None:                                   # T02: the engine stats the file once per step
        kill = bool(config.KILL_FILE and os.path.exists(config.KILL_FILE))
    if kill:
        return "KILL switch: no new entries (delete data/KILL to resume)"
    if book.name in config.CONTROLS:
        return ""
    lim = book.p.get("day_stop_pct") or config.DAILY_LOSS_STOP_PCT   # 27 Oct: a book may carry its own daily stop
    if lim > 0:
        dd = 100.0 * (book.capital / config.START_CAPITAL - 1.0)
        if dd <= -lim:
            book.blocked = f"daily stop: {dd:+.1f} % on the day"
            return f"DAILY STOP: book is {dd:+.1f} % on the day (limit -{lim:.0f} %)"
    # An exemption only matters for an enabled rule. Read the current
    # settings on every decision, including when reusing a step clock.
    n = config.LOSS_STREAK_N
    if (n > 0 and not book.p.get("no_streak_pause") and len(book.trades) >= n
            and all(t["ret_pct"] <= 0 for t in book.trades[-n:])):
        if config.LOSS_STREAK_PAUSE_S <= 0:          # D-117: 0 = stopped for the rest of the day
            book.blocked = f"{n} losses in a row: stopped for the day"
            return f"DAILY STOP: {n} losses in a row, stopped for the day"
        t_out = book.trades[-1].get("t_out")
        if t_out is not None and ctx["now_s"] - t_out < config.LOSS_STREAK_PAUSE_S:
            left = config.LOSS_STREAK_PAUSE_S - (ctx["now_s"] - t_out)
            return f"pause: {n} losses in a row, {left / 60:.0f} min left"
    cap = config.MAX_ENTRIES_PER_DAY
    if cap > 0 and not book.p.get("no_trade_cap") and len(book.trades) + (1 if book.pos else 0) >= cap:
        return f"DAILY STOP: {cap} entries taken today (limit)"
    end = config.EXPIRY_ENTRY_END
    if end and not book.p.get("expiry_window_exempt") and (now := ctx.get("now_dt")) is not None:
        clock = ctx.get("_entry_clock")
        if not clock or clock[0] is not now or clock[1] != ctx.get("w0"):
            clock = entry_clock(now, ctx.get("w0"))
        if clock[3] and clock[4] >= config.mins(end):
            return "expiry day: no new entries after %02d:%02d" % tuple(end)
    return ""


def _fx(ctx):
    """D-109: the futures price exits are measured on — the bid/ask mid when available."""
    if config.FUT_EXIT_ON_MID and ctx.get("fut_mid"):
        return float(ctx["fut_mid"])
    return ctx["fut"]


def _sync(p, dom, d):
    """Synchrony in direction d. D-100: a `novol` variant reads S without the per-stock volume test."""
    if p.get("novol"):
        return dom.get("S_up_nv", 0.0) if d > 0 else dom.get("S_dn_nv", 0.0)
    return dom["S_up"] if d > 0 else dom["S_dn"]


def evaluate_entry(book, ctx, gates):
    """Returns (fire: bool, reason: str). One composite condition, one reason."""
    p = book.p
    dom = ctx["domino"]
    ep = ctx["episode"]
    now = ctx["now_dt"]
    clock = ctx.get("_entry_clock")
    if not clock or clock[0] is not now:
        clock = entry_clock(now, ctx.get("w0"))
    momentum = p.get("momentum")
    if momentum:
        _momentum_rearm(book, ctx)
    if p.get("pb_gap_block_s"):
        _track_gap(book, ctx)
    if book.pos is not None:
        return False, "in position"
    if book.ctl.get("pending_entry"):
        return False, "entry pending"
    if not clock[2]:
        return False, "outside entry window"
    bo = ctx.get("blackout")
    if bo and bo.get("on"):                  # D-063: no entry on frozen or just-resumed data
        return False, f"DATA GAP: {bo.get('why') or 'feed recovering'}"
    last_x = getattr(book, "last_exit_s", None)
    if last_x is not None:
        cool = p.get("cooldown_s", config.REENTRY_COOLDOWN_S)
        if cool > 0 and ctx["now_s"] - last_x < cool:
            # D-109 (owner): no re-entry for 60 s after any exit — on 19 Oct the books flipped PE -> CE in 1 s
            return False, f"cool-down: {cool - (ctx['now_s'] - last_x):.0f} s after the last exit"
    brake = _daily_brake(book, ctx)          # D-113: per-book daily loss stop and losing-streak pause
    if brake:
        return False, brake
    if p.get("spot_dc"):                     # D-116: council-4 spot breakout book
        return evaluate_spot_breakout(book, ctx)
    if p.get("fade_switch"):                 # D-121: council-4 m14 follow/fade switch (shadow)
        return evaluate_fade_switch(book, ctx)
    if p.get("gen"):                         # 9 Nov: second-generation books (apex/engine/gen2.py)
        return evaluate_gen(book, ctx)
    if p.get("spike"):                       # straddle_spike book: the owner's gamma-leg idea
        return evaluate_spike_entry(book, ctx, gates)
    if p.get("random"):                      # control: random entry time, same exits
        return evaluate_random_entry(book, ctx)
    if momentum:                             # control: raw premium momentum, no theta model
        return evaluate_momentum_entry(book, ctx, gates)
    if ep is None:
        return False, "no episode"
    if ep.get("gap"):
        return False, "episode began in a data gap"
    if ep["id"] in book.fired_episodes:
        return False, "already traded this episode"
    d = dom["dir"]
    if d != ep["dir"]:
        return False, "impulse against the episode"
    z = dom["z"] * d
    S = _sync(p, dom, d)
    gap = dom.get("gap", 0.0) * d
    if p.get("gap_star"):                    # basket-gap variant: the basket leads, futures lag
        if gap < p["gap_star"]:
            return False, f"basket gap {gap:.1f} < {p['gap_star']}"
        if z < p["m_star"]:
            return False, f"impulse z {z:.1f} < {p['m_star']}"
    elif z < p["m_star"]:
        return False, f"impulse z {z:.1f} < {p['m_star']}"
    r15 = abs(dom["r15"]) if dom.get("r15") is not None else None
    if config.MIN_IMPULSE_PTS > 0 and r15 is not None and r15 < config.MIN_IMPULSE_PTS:
        # D-109 (owner): in a quiet market sigma15 shrinks to ~5 pts and a 10-pt wiggle reads z = 2
        return False, f"impulse {r15:.0f} pts < {config.MIN_IMPULSE_PTS:.0f} pt floor"
    if S < p["s_star"]:
        return False, f"synchrony {S:.2f} < {p['s_star']}"
    if p.get("trend"):                       # D-114 variant: only with the 30-min futures direction
        tr = ctx.get("trend30")
        if tr is None:
            return False, "trend: 30-min history not ready"
        if tr * d < config.TREND_MIN_PTS:
            return False, f"trend: 30-min move {tr:+.0f} pts is not with the {'UP' if d > 0 else 'DOWN'} impulse"
    moved = abs(ctx["fut"] - ep["fut0"])
    if moved > p["L_star"] * dom["sigma15"]:
        return False, f"LATE: futures already {moved:.0f} pts since onset"
    # O-1 (owner, 18 Oct): the trigger keeps the nearest-strike IV rise; the pre-registered variant
    # "iv_interp" applies the same frozen 1.5-pt cap to IV interpolated at the forward instead.
    iv_rise = ctx.get("iv_rise_interp") if p.get("iv_interp") else ctx.get("iv_rise_since_onset")
    if iv_rise is not None and iv_rise > config.IV_RISE_CAP:
        return False, f"LATE: ATM IV +{iv_rise:.1f} since onset"
    bg = base_gate(book, ctx, d)             # D-112
    if bg:
        return False, bg
    for g in gates:                         # advisors promoted by the learning loop
        if ctx["advisors"].get(g, {}).get("veto"):
            return False, f"gate {g}: {ctx['advisors'][g]['why']}"
    return True, (f"{ep['type'].lower()} move {'UP' if d > 0 else 'DOWN'}: futures z {z:.1f}, "
                  f"synchrony {S:.0%}, first mover {ep['first'] or '—'}, "
                  f"{moved:.0f} pts since onset")


def evaluate_spike_entry(book, ctx, gates):
    """straddle_spike book: a directional spike on the anchored straddle, caught early,
    with the carrying leg's delta rising. One trade per spike (spike ids are stored
    negated in fired_episodes so they never collide with episode ids)."""
    sw = ctx.get("straddle_watch") or {}
    sp = sw.get("spike")
    if not sp:
        return False, f"straddle {sw.get('state', 'warming').lower()}"
    if -int(sp["id"]) in book.fired_episodes:
        return False, "already traded this spike"
    if int(sp["id"]) in (ctx.get("tainted_spikes") or ()):
        return False, "spike began in or just after a data gap"
    if sp.get("age", 0.0) > config.SPIKE_ENTRY_MAX_AGE_S:
        return False, f"LATE: spike is {sp['age']:.0f} s old"
    leg = (sw.get("legs") or {}).get(sp["leg"]) or {}
    dd = leg.get("ddelta")
    if dd is None or dd < config.SPIKE_MIN_DDELTA:
        return False, f"{sp['leg']} delta not rising ({dd})"
    bg = base_gate(book, ctx, 1 if sp["leg"] == "CE" else -1)     # D-112
    if bg:
        return False, bg
    for g in gates:
        if ctx["advisors"].get(g, {}).get("veto"):
            return False, f"gate {g}: {ctx['advisors'][g]['why']}"
    return True, (f"straddle {sw['K']:.0f} spiked +{sp['peak_excess']:.1f} over theta; {sp['leg']} leg carries it "
                  f"(delta {leg.get('delta5')}→{leg.get('delta')}, gamma {leg.get('gamma')}), {sp['age']:.0f} s in")


# ── control books (D-065): they can never become champion; they exist to be beaten ──
# 7 Nov (review 11): fired ids share ONE set per book (fired_episodes), so the families' id ranges must never overlap:
# domino episodes +int(now_s*10) (~+1.8e10); straddle spikes -int(spike id) (~-1.8e9); random -(1e7 + sod);
# momentum -(2e7 + sod); spot -(3e10 + now_s); fade -(4e10 + now_s). Keep any new family clear of these.
RANDOM_ID0 = 10 ** 7             # fired ids for control books, negative and clear of spike ids
SPOT_ID0 = 3 * 10 ** 10          # D-116 spot-breakout fire ids
FADE_ID0 = 4 * 10 ** 10          # D-121 fade-switch fire ids
MOMENTUM_ID0 = 2 * 10 ** 7


def _sod(now_dt):
    return now_dt.hour * 3600 + now_dt.minute * 60 + now_dt.second


def random_schedule(day, name):
    """Deterministic (per day and book) Poisson schedule of entry times, seconds of day,
    uniformly inside the entry window — reproducible in replay."""
    rng = random.Random(f"{day}:{name}")
    lo = config.mins(config.SUPPRESS_UNTIL) * 60
    hi = config.mins(config.last_entry(day)) * 60
    n, t = 0, 0.0
    lam = config.RANDOM_ENTRIES_PER_DAY
    while True:                              # Poisson count by exponential gaps on [0, 1)
        t += rng.expovariate(lam)
        if t >= 1.0:
            break
        n += 1
    return sorted(int(rng.uniform(lo, hi)) for _ in range(n))


def evaluate_random_entry(book, ctx):
    if "sched" not in book.ctl:
        book.ctl["sched"] = random_schedule(book.day, book.name)
    sod = _sod(ctx["now_dt"])
    # council m15: a slot missed while entries were blocked (data gap, in a trade) is deferred to the
    # next allowed moment instead of expiring after 60 s; when several are pending only the latest
    # fires and the older ones are recorded as skipped, so a long block never causes a burst.
    skipped = book.ctl.setdefault("skipped", [])
    due = [t for t in book.ctl["sched"] if t <= sod and -(RANDOM_ID0 + t) not in book.fired_episodes
           and t not in skipped]
    if len(due) > 1:
        skipped.extend(due[:-1])
        due = due[-1:]
    if not due:
        nxt = [t for t in book.ctl["sched"] if t > sod]
        return False, (f"next random entry {nxt[0] // 3600:02d}:{nxt[0] % 3600 // 60:02d}" if nxt else "no more random entries today")
    r60 = ctx.get("fut_r60")
    if (ctx.get("blackout") or {}).get("settling_s", 0.0) > 240.0:
        return False, "DATA GAP: 1-min window settling"
    if not r60:
        return False, "no futures move to take a side from"
    t = due[0]
    book.ctl.update({"dir": 1 if r60 > 0 else -1, "fire_id": -(RANDOM_ID0 + t), "ep_type": "RANDOM"})
    return True, f"random entry (scheduled {t // 3600:02d}:{t % 3600 // 60:02d}), side from futures 1-min move {r60:+.1f}"


def _momentum_thr(sw):
    px = sw.get("px") or 0.0
    return max(config.SPIKE_MIN_PTS, config.SPIKE_MIN_FRAC * px)


def _momentum_rearm(book, ctx):
    sw = ctx.get("straddle_watch") or {}
    legs = sw.get("legs") or {}
    armed = book.ctl.setdefault("armed", {"CE": True, "PE": True})
    thr = _momentum_thr(sw)
    for leg in ("CE", "PE"):
        c = (legs.get(leg) or {}).get("chg5")
        if c is not None and c < 0.5 * thr:
            armed[leg] = True


def evaluate_momentum_entry(book, ctx, gates):
    """Same size floors, entry window and delta-rise filter as straddle_spike, but on the
    leg's RAW 5-min rise: no theta path, no quiet-time scale, no 60/35 attribution."""
    sw = ctx.get("straddle_watch") or {}
    legs = sw.get("legs") or {}
    armed = book.ctl.setdefault("armed", {"CE": True, "PE": True})
    thr = _momentum_thr(sw)
    settle = (ctx.get("blackout") or {}).get("settling_s") or 0.0
    if settle > 0:                             # the 5-min leg change still contains the gap jump
        return False, f"DATA GAP: 5-min window settling, {settle:.0f} s left"
    cands = []
    for leg in ("CE", "PE"):
        lv = legs.get(leg) or {}
        c, dd = lv.get("chg5"), lv.get("ddelta")
        if armed.get(leg) and c is not None and c >= thr and dd is not None and dd >= config.SPIKE_MIN_DDELTA:
            cands.append((c, leg))
    if not cands:
        return False, f"no leg up {thr:.1f}+ pts in 5 min with delta rising"
    for g in gates:
        if ctx["advisors"].get(g, {}).get("veto"):
            return False, f"gate {g}: {ctx['advisors'][g]['why']}"
    c, leg = max(cands)
    armed[leg] = False
    book.ctl.update({"leg": leg, "dir": 1 if leg == "CE" else -1,
                     "fire_id": -(MOMENTUM_ID0 + _sod(ctx["now_dt"])), "ep_type": "PREMIUM-MOMENTUM"})
    return True, f"{leg} leg of {sw.get('K', 0):.0f} up {c:.1f} pts in 5 min (no theta model)"


_SETUP_KEYS_ALL = ("fire_id", "ep_type", "dir", "leg", "pb_trade", "orb_trade", "trig_str", "trig_unit",
                   "fill")                            # 24 Dec: a refused or lapsed filler left its mark on the next, ordinary trade


LAPSED_KEEP = 60            # signals that never became a trade, kept per book and day (25 Dec, docs/193)


def _price(x):
    """A usable price, or None: a missing, zero or broken quote is never recorded as a number."""
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    return round(x, 2) if math.isfinite(x) and x > 0 else None


def request_entry(book, ctx, opt, reason):
    """D-126: an entry is not filled on the print that was on the screen when the trigger fired (it predates the
    move). The book waits for the FIRST print of the contract that arrives after the trigger, at most
    ENTRY_FILL_MAX_S. Returns None (nothing opened yet); try_fill_entry completes or lapses it."""
    d = 1 if opt.get("rr") == "CE" else -1           # 7 Nov (B17): the photograph at the TRIGGER, not the fill
    try:
        from .edge import signed as _edge_signed
        edge_trig = _edge_signed(ctx.get("edge"), d)
    except Exception:
        edge_trig = None
    try:                                               # 7 Nov (stage 2): the weather photograph, same moment
        from .weather import photo as _weather_photo
        weather_trig = _weather_photo(ctx, d, opt, book, reason)
    except Exception:
        weather_trig = None
    fires = ctx.get("fires")                           # 8 Nov (docs/27 item 67): how many books fire this step
    if fires is not None and not book.name.endswith("#cf") and not book.p.get("gen") and not book.p.get("twin"):   # 9 Nov: the second-generation
        # books do not count in "books firing this step" (agree_same, R-019 / R-020 were frozen on the older books)
        cur = fires.setdefault("cur", {})
        cur[opt.get("rr")] = cur.get(opt.get("rr"), 0) + 1
    book.ctl["pending_entry"] = {"t": ctx["now_s"], "time": ctx["now_dt"].strftime("%H:%M:%S"), "key": opt["key"],
                                 "id": opt["id"], "why": reason, "trigger_ltp": opt.get("ltp"),
                                 # 25 Dec (docs/193): the price on offer at the signal. Record only, no rule reads it
                                 "trigger_bid": _price(opt.get("bid")), "trigger_ask": _price(opt.get("ask")),
                                 "trigger_quote_age": opt.get("age"),
                                 "d": d, "fut_trig": ctx.get("fut"),    # 10 Nov (photo items 120, 122)
                                 "signal_trig": _signal_snapshot(ctx, d), "edge_trig": edge_trig,
                                 "weather_trig": weather_trig,
                                 "want": book.ctl.get("want") if book.p.get("gen") in config.PRED_BOOKS else None,
                                 "ctl": {k: book.ctl.get(k) for k in _SETUP_KEYS_ALL}}   # 28 Oct: strength too
    return None


ENGINE_STALL_S = 1.0        # a step this long (market seconds) while an entry waited is the engine's delay, not the market's


def entry_wait_s(book, pe, ctx):
    """How long this book's pending entry may wait for a print: config.ENTRY_FILL_MAX_S for every book. A shadow twin
    with entry_wait_exp waits that long on the option's OWN expiry day (15 Nov, docs/64 section 6; no live book has
    the key, config.validate requires twin=True)."""
    ew = book.p.get("entry_wait_exp")
    if ew:
        try:
            if str(pe["key"]).split("|")[2] == ctx["now_dt"].strftime("%Y-%m-%d"):
                return max(config.ENTRY_FILL_MAX_S, float(ew))
        except (KeyError, IndexError, AttributeError, TypeError, ValueError):
            pass
    return config.ENTRY_FILL_MAX_S


def _post_trigger_print(quote, trigger, now):
    """A refreshed receive timestamp cannot turn a known older print into a fill.

    Exchange last-trade times have one-second granularity. In the same
    second keep D-126's receipt ordering. Without LTT retain the feed's
    receipt-time convention and make no stronger claim.
    """
    if not quote or not quote.get("ltp"):
        return False
    age, stamp = quote.get("age"), quote.get("ltt")
    if age is None or not 0 <= age < now - trigger:
        return False
    return stamp is None or (math.isfinite(stamp) and math.floor(trigger) <= stamp <= now + 2)


def try_fill_entry(book, ctx):
    """D-126: fill a pending entry on the first print after its trigger. Returns (pos|None, reason).

    15 Nov (owner: "Yes, change it"; docs/64 section 6.6): the window (entry_wait_s, 3 s) is how long the option may
    stay silent. A look that comes after it BECAUSE THE ENGINE'S OWN STEP WAS SLOW (a step gap of ENGINE_STALL_S or
    more while the entry waited) still fills when the option has printed since the trigger, at the price then on the
    screen, with late_entry on the trade, up to config.ENTRY_LATE_LOOK_MAX_S after the trigger. Before this an entry
    older than the window was dropped unseen: on 9 Nov that cost 36 of 48 chosen entries, each with a fresh price
    inside one second.
    16 Nov (independent review before the first live session): the first version filled on ANY print since the
    trigger, so with an engine that keeps up an option silent for 3 s and printing at 3.5 s was still bought at the
    next look (the champion-family books look once a second). The late fill now needs the engine's own delay; with an
    engine that keeps up the rule is D-126 as it was. The kill switch also ends a waiting entry."""
    pe = book.ctl.get("pending_entry")
    if not pe:
        return None, ""
    now = ctx["now_s"]
    waited = now - pe["t"]
    bo = ctx.get("blackout") or {}
    o = (ctx.get("by_key") or {}).get(pe["key"])
    gap = ctx.get("step_gap") or 0.0                  # 10 Nov: the longest engine step while this entry waited
    if gap > pe.get("max_gap", 0.0):
        pe["max_gap"] = gap
    max_s = entry_wait_s(book, pe, ctx)
    late_cap = max(max_s, config.ENTRY_LATE_LOOK_MAX_S)
    printed = _post_trigger_print(o, pe["t"], now)
    stalled = pe.get("max_gap", 0.0) >= ENGINE_STALL_S   # the engine's own step was slow while this entry waited
    too_late = waited > late_cap                      # even a printed option is not bought this long after its signal
    kill = bool(ctx.get("kill"))                      # D-117: the kill switch stops an entry that has not filled yet
    if bo.get("on") or kill or too_late or (waited > max_s and not (printed and stalled)) or (
            ctx.get("now_dt") is not None and config.hm(ctx["now_dt"]) >= config.mins(config.last_entry(ctx["now_dt"]))):
        book.ctl.pop("pending_entry", None)
        for k in _SETUP_KEYS_ALL:
            book.ctl.pop(k, None)
        if bo.get("on"):
            why = "data gap"
        elif kill:
            why = "kill switch"
        elif too_late and printed and stalled:
            why = f"the engine looked {waited:.1f} s after the trigger, over the {late_cap:.0f} s limit"
        else:
            why = f"no print on {pe['key'].split('|')[-2]} {pe['key'].split('|')[-1]} within {max_s:.0f} s"
        if not bo.get("on") and not kill and pe.get("max_gap", 0.0) >= ENGINE_STALL_S:
            # 10 Nov: on 9 Nov 27 of 36 lapses came while the engine itself stood still for seconds; the reason said
            # "no print", which blamed the market. A lapse during a stalled step now says so (a tag, the fill rule is unchanged).
            why += f" [engine stalled {pe['max_gap']:.1f} s]"
        if not bo.get("on") and not kill:             # 10 Nov (photo item 120): a lapsed request is remembered until the
            rl = book.ctl.setdefault("req_log", [])   # book next fills, so a retry is known to be a retry
            rl.append([pe["t"], pe.get("d")])
            del rl[:-50]
        # 25 Dec (docs/193): what a missed signal would have cost. A new list each time: a save may hold the old one
        book.ctl["lapsed_signals"] = ((book.ctl.get("lapsed_signals") or []) + [{"t": pe["t"], "time": pe.get("time"), "key": pe["key"], "trigger_bid": pe.get("trigger_bid"),
                     "trigger_ask": pe.get("trigger_ask"), "bid": _price((o or {}).get("bid")),
                     "ask": _price((o or {}).get("ask")), "waited_s": round(waited, 2), "why": why}])[-LAPSED_KEEP:]
        book.blocked = f"entry lapsed: {why}"
        return None, f"entry lapsed: {why}"
    if not printed:
        return None, f"entry pending: waiting for a print on {pe['key'].split('|')[-2]} {pe['key'].split('|')[-1]} ({waited:.1f} s)"
    for k, v in pe["ctl"].items():                    # the direction / fire id the trigger set
        if v is not None:
            book.ctl[k] = v
    book.ctl.pop("pending_entry", None)
    pos = open_trade(book, ctx, o, pe["why"], trigger=pe)
    if not pos:                                       # 7 Nov (F5): e.g. unaffordable; the restored trigger keys
        for k in _SETUP_KEYS_ALL:                     # must not survive to steer the book's next entry
            book.ctl.pop(k, None)
    if pos:
        pos["trigger_t"] = pe["t"]
        pos["trigger_time"] = pe["time"]
        if pe.get("want"):                             # 11 Nov (docs/42 A): the forecast behind this fill, by identity
            w = pe["want"]
            sk = f"NIFTY|OPT|{w[3] or ctx.get('w0')}|{int(w[0])}|{w[1]}"
            pos["fc_sig"] = {"id": w[2], "key": sk, "same": pos.get("key") == sk, "signal": w[4] if len(w) > 4 else None}
            led = getattr((ctx or {}).get("pred"), "led", None)
            if led is not None and w[2]:
                try:
                    led.link(w[2], "fill", ctx["now_s"], book=book.name, key=pos.get("key"), entry=pos.get("entry"),
                             same_contract=pos["fc_sig"]["same"], waited_s=round(waited, 2))
                except KeyError:
                    pass
        pos["signal_trig"] = pe.get("signal_trig")     # 7 Nov (B17): what the trigger saw (signal / edge_in = at fill)
        pos["edge_trig"] = pe.get("edge_trig")
        pos["weather_trig"] = pe.get("weather_trig")   # 7 Nov (stage 2): the eight factors at the trigger
        pos["trigger_ltp"] = pe["trigger_ltp"]
        for k in ("trigger_bid", "trigger_ask", "trigger_quote_age"):   # 25 Dec (docs/193): record only
            pos[k] = pe.get(k)
        paid = _price(pos.get("entry_ask"))
        pos["ask_slip"] = round(paid - pe["trigger_ask"], 2) if paid and pe.get("trigger_ask") else None
        pos["fill_delay_s"] = round(waited, 2)
        if waited > config.ENTRY_FILL_MAX_S:           # 15 Nov: a look that came after the window (the engine was
            pos["late_entry"] = True                   # late), or a twin with a longer wait and a quiet option
            pos["late_gap_s"] = round(pe.get("max_gap", 0.0), 2)   # the longest engine step while it waited
        pos["fill_slip"] = round(pos["entry"] - pe["trigger_ltp"], 2) if pe.get("trigger_ltp") else None
        try:                                           # 10 Nov (photo item 122): how the fill was observed
            from .weather5 import fill_evidence
            pos["fill_ev"] = fill_evidence(pe, o, waited, ctx)
        except Exception:                              # noqa: BLE001
            pos["fill_ev"] = None
        book.ctl.pop("req_log", None)                  # item 120: the opportunity was taken
        return pos, pe["why"]
    return None, book.blocked or "entry rejected"


def open_trade(book, ctx, opt, reason, *, trigger=None):
    px = opt["ltp"]
    lots = config.all_in_lots(book.capital, px)   # owner's rule: all-in on every trade, no position sizing
    if lots < 1:
        book.blocked = f"premium ₹{px:.1f} unaffordable"
        return None
    d = 1 if opt["rr"] == "CE" else -1
    qty = lots * config.LOT_SIZE
    ep = ctx.get("episode") or {}
    sp = (ctx.get("straddle_watch") or {}).get("spike") if book.p.get("spike") else None
    ep_id = -int(sp["id"]) if sp else ep.get("id")
    ep_type = "STRADDLE-SPIKE" if sp else ep.get("type")
    if book.ctl.get("fire_id") is not None:          # control books carry their own id
        ep_id, ep_type = book.ctl["fire_id"], book.ctl.get("ep_type")
    book.pos = {
        "key": opt["key"], "id": opt["id"], "strike": opt["strike"], "rr": opt["rr"],
        "expiry": opt["expiry"], "lots": lots, "qty": qty, "slices": config.slices(qty, ctx["now_dt"].date()),
        "entry": px, "entry_bid": opt.get("bid"), "entry_ask": opt.get("ask"),
        "t_in": ctx["now_s"], "time_in": ctx["now_dt"].strftime("%H:%M:%S"),
        "dir": d, "fut_in": _fx(ctx), "best": _fx(ctx), "trail": False, "fut_in_ltp": ctx["fut"], "spot_in": ctx.get("spot"),
        "delta_in": opt.get("delta"), "iv_in": opt.get("iv"),
        "why": reason, "advisors": ctx["advisors"], "episode": ep_id,
        "ep_type": ep_type, "peak_pts": 0.0, "best_prem": px, "gap": False,
        "regime": (ctx.get("regime") or {}).get("state"),
        "phase_in": config.session_phase(ctx["now_dt"]),    # D-094: CTS / CAS-ENTRY / ... (data only)
        "signal": _signal_snapshot(ctx, d),                  # D-115: what the trigger saw at entry
    }
    book.pos.update(_entry_observers(ctx, opt))
    try:                                             # D-136: the data snapshot at entry, in the trade's direction
        from .edge import signed as _edge_signed
        book.pos["edge_in"] = _edge_signed(ctx.get("edge"), d)
    except Exception:
        pass
    if book.p.get("gen"):                            # 10 Nov (docs/38 O4): the signal's bracket, fixed at the fill
        book.pos["gx"] = gen_bracket(book, ctx, ep_id)
    if book.ctl.get("pb_trade"):                     # D-134: the impulse is frozen on the position (stop/target never slide)
        book.pos["pb"] = dict(book.ctl["pb_trade"])
    if book.ctl.get("orb_trade"):                    # D-141: the opening range is frozen on the position
        book.pos["orb"] = dict(book.ctl["orb_trade"])
    if book.p.get("lvl_book") or book.p.get("entry_mode") == "orb":
        try:                                         # D-141: the levels ahead, fixed at entry
            ds, sp0 = ctx.get("day_obj"), ctx.get("spot")
            book.pos["lv_ahead"] = [[round(a, 2), b] for a, b in ds.ahead(sp0, d)] if (ds is not None and sp0) else []
        except Exception:
            book.pos["lv_ahead"] = []
    try:                                             # 27 Oct: the held premium's own support / resistance (evidence)
        sl = ctx.get("strike_lv")
        if sl is not None:
            book.pos["sr_in"] = sl.view(opt["key"], px, ctx["now_s"])
    except Exception:
        pass
    try:                                             # 21 Nov: Advance Target Probabilities & Holding Conviction (100-Agent Council)
        from .trade_conviction import compute_trade_conviction
        # The delayed fill runs before try_fill_entry copies the trigger fields.
        # Do not replace that photograph with the weather on the fill step.
        from .summit_entry import finite
        matched = bool(trigger and trigger.get("key") == opt["key"]
                       and finite(trigger.get("t")) and trigger["t"] <= ctx["now_s"])
        weather = trigger.get("weather_trig") if matched else None
        cv_ctx = dict(ctx, weather_trig=weather or {})
        if trigger is not None:
            cv_ctx["weather"] = weather or {}
        cv = compute_trade_conviction(cv_ctx, dict(opt, entry=px), book, reason)
        cv["provenance"] = {"basis": "fill", "fill_t": ctx["now_s"],
                            "trigger_t": trigger["t"] if matched else None,
                            "weather": ("trigger" if weather else "unavailable" if trigger is not None
                                        or not ctx.get("weather") else "fill")}
        book.pos["conviction"] = cv
    except Exception:
        pass
    if ep_id is not None:
        book.fired_episodes.add(ep_id)
    if book.ctl.get("trig_str") is not None:          # 27 Oct: trigger strength (re-entry rule)
        book.pos["trig_str"] = book.ctl["trig_str"]
        book.pos["trig_unit"] = book.ctl.get("trig_unit")
    if book.ctl.pop("fill", None):                    # 28 Oct (team 15): a filler exits on its own premium bracket
        book.pos["fill"] = True
    book.ctl.pop("reentry", None)                    # a new trade starts a new chain
    for k in ("fire_id", "ep_type", "dir", "leg", "pb_trade", "orb_trade", "trig_str", "trig_unit"):
        book.ctl.pop(k, None)
    return book.pos


def _record_premium_peak(pos, px, now_s):
    """Update LTP excursion and its clock together for continuation telemetry."""
    gain = px - pos["entry"]
    if gain > pos.get("peak_pts", 0.0):
        pos["peak_pts"] = gain
        pos["peak_t"] = now_s


def check_exit(book, ctx):
    pos = book.pos
    if pos is None:
        return None
    p = book.p
    d = pos["dir"]
    fut = _fx(ctx)
    o = ctx.get("by_key", {}).get(pos["key"])    # by KEY only: row ids are renumbered on a feed restart
    if o is None:
        cand = ctx.get("by_id", {}).get(pos["id"])
        o = cand if (cand and cand.get("key") == pos["key"]) else None
    if o and o["id"] != pos["id"]:
        pos["id"] = o["id"]                      # the contract's row moved (feed restart / re-centre)
    bo = ctx.get("blackout") or {}
    in_gap = bool(bo.get("on"))
    if in_gap:
        pos["gap"] = True
    # O-4: price decisions are frozen only while the data itself is frozen or implausible; in the resume
    # phase (fresh quotes arriving again, not after a bad print) stops and trails fire as normal.
    blackout = in_gap and not bo.get("exits_ok", False)
    px = o["ltp"] if o and o["ltp"] else None
    fresh = (o is None or o.get("age") is None or o.get("age") <= config.EXIT_QUOTE_STALE_S)
    if px and not blackout:
        pos["last"] = px
        if fresh:
            _record_premium_peak(pos, px, ctx["now_s"])
            pos["best_prem"] = max(pos.get("best_prem", pos["entry"]), px)
            pos["worst_pts"] = min(pos.get("worst_pts") or 0.0, px - pos["entry"])   # 7 Nov: for the diaries
        try:                                      # 10 Nov (items 123-126): the continuation photograph, observer only
            _w5.hold_tick(pos, ctx, o)
        except Exception:                         # noqa: BLE001
            pass
    fav = (fut - pos["fut_in"]) * d
    if not blackout:                              # a frozen or implausible print must not move the trail
        pos["best"] = max(pos["best"], fut) if d > 0 else min(pos["best"], fut)
    best_fav = (pos["best"] - pos["fut_in"]) * d
    reason = None
    prem = None                                   # 24 Dec: a sale decided by the option's own price, not by the index
    fixes = config.live_fixes(book.day)
    dom = ctx["domino"]
    if p.get("spot_trail") and pos.get("fill"):   # 28 Oct (team 15): retest filler, premium bracket only
        reason = None
        sp = ctx.get("spot")
        if sp is not None and not blackout:       # 24 Dec: the one-trade-per-swing rule reads this at the sale; a filler
            b0 = pos.get("best_spot", pos.get("spot_in") or sp)          # never kept it and broke the rule 189 times
            nb = max(b0, sp) if d > 0 else min(b0, sp)
            if nb != pos.get("best_spot"):
                pos["best_spot_t"] = ctx["now_s"]
            pos["best_spot"] = nb
        if not blackout and px and o and o.get("age") is not None and o["age"] <= config.EXIT_QUOTE_STALE_S:
            r = 100.0 * (px / pos["entry"] - 1.0)
            if r >= p.get("fill_tgt", 10.0):
                reason = f"TARGET (filler premium +{r:.1f} %)"
            elif r <= -p.get("fill_stop", 7.0):
                reason = f"STOP (filler premium {r:.1f} %)"
        if reason is None and not blackout:
            gt_reason = _hard_stop_gain_trail(book, ctx, pos, px, o)
            if gt_reason:
                reason = gt_reason
            elif p.get("lock_pct"):
                lock_reason = _premium_lock_exit(book, ctx, pos, px, o)
                if lock_reason:
                    reason = lock_reason
        prem = reason if fixes else None
        S_opp = -1.0
    elif p.get("spot_trail"):                     # D-116: spot books exit on the spot trail only
        reason = None if blackout else _spot_trail_exit(book, ctx, pos)
        if p.get("prem_tgt") and not blackout:       # D-141: premium-booking books exit on the premium only
            reason = prem = _premium_book_exit(book, pos, px, o)
        if reason is None and not blackout and p.get("lvl_book"):
            reason = _level_book_exit(book, ctx, pos)
        lock_reason = None if blackout else _premium_lock_exit(book, ctx, pos, px, o)
        gt_reason = None if blackout else _hard_stop_gain_trail(book, ctx, pos, px, o)   # 27 Oct
        if reason is None and gt_reason:
            reason = gt_reason
        if reason is None and lock_reason:
            reason = lock_reason
        elif reason and pos.get("lock_armed"):
            reason = f"{reason} (locked {p['lock_pct']:+.0f} % at {pos['lock_armed_at']})"
        sa = ctx.get("spot_age")
        prem = (prem or gt_reason or lock_reason) if fixes else None
        if prem and sa is not None and sa > config.EXIT_FUT_STALE_S:
            reason = prem                         # 24 Dec: the index is silent or not trusted; the option's own stop leads
        if reason is None and not blackout and sa is not None and sa > config.SPOT_FROZEN_EXIT_S:
            # D-124 (review): the index has stopped arriving; a trail on a frozen number is no stop at all.
            # Fall back to the futures-mid stop/trail at spot_trail points so the position is never unprotected.
            best_fav = (pos["best"] - pos["fut_in"]) * d
            lvl = (pos["best"] - d * p["spot_trail"]) if best_fav >= p["spot_trail"] else (pos["fut_in"] - d * p["spot_trail"])
            if (fut - lvl) * d <= 0:
                reason = "STOP (futures: spot quote %.0f s old)" % sa
        S_opp = -1.0
    elif p.get("fade_switch"):                    # D-121: bracket only (no trail, no thesis-void)
        reason = None if blackout else _bracket_exit(book, ctx, pos, fut)
        S_opp = -1.0
    elif p.get("gen"):                            # 9 Nov: the signal's own bracket and thesis stop (no trail, no void)
        reason = None if blackout else _gen_exit(book, ctx, pos, fut)
        S_opp = -1.0
    else:
        if best_fav >= p["d_star"]:
            pos["trail"] = True
        stop_level = (pos["best"] - d * p["d_star"]) if pos["trail"] else (pos["fut_in"] - d * p["d_star"])
        pos["stop_fut"] = stop_level
        if (fut - stop_level) * d <= 0:
            reason = "TRAIL" if pos["trail"] else "STOP"
        S_opp = _sync(dict(p, novol=True) if p.get("tv_novol") else p, dom, -d)
    if S_opp >= p.get("s_exit", p["s_star"]) and dom["z"] * d <= -1.0:
        # D-109 (owner): the flip must persist THESIS_VOID_HOLD_S, not one 100-ms reading
        pos.setdefault("tv_since", ctx["now_s"])
        if pos["tv_since"] is None:
            pos["tv_since"] = ctx["now_s"]
        if reason is None and ctx["now_s"] - pos["tv_since"] >= p.get("tv_hold_s", config.THESIS_VOID_HOLD_S):
            reason = "THESIS-VOID (synchrony flipped)"
    else:
        pos["tv_since"] = None
    if reason is None and p.get("exit_book") and o is not None:
        bk = ctx.get("book_state", {}).get(o["id"])
        # sellers refilling on the held contract (both qty and orders) while futures have stalled
        if bk and bk["opp_q"] == 1 and bk["opp_o"] == 1 and fav < 0.5 * p["d_star"] and ctx["now_s"] - pos["t_in"] > 20:
            reason = "BOOK (sellers refilled on the held contract)"
    now = ctx["now_dt"]
    hmn = config.hm(now)
    zero_dte = pos["expiry"] == now.date().isoformat()
    mh = 0 if (p.get("fade_switch") or p.get("gen")) else (p.get("max_hold_s") or 0)   # fade_switch keeps its own bracket clock
    mh0 = p.get("dte0_max_hold_s") or 0                # 27 Oct (owner): do not hold long on expiry day (theta)
    if reason is None and mh0 > 0 and zero_dte and ctx["now_s"] - pos["t_in"] >= mh0:
        reason = "TIME (expiry day, max hold %d min)" % (mh0 // 60)
    if reason is None and mh > 0 and ctx["now_s"] - pos["t_in"] >= mh:
        reason = "TIME (max hold %d min)" % (mh // 60)   # 27 Oct: the move did not come in time; theta wins from here
    if reason is None and p.get("pb_flatten") and hmn >= config.mins(tuple(p["pb_flatten"])):
        reason = "TIME (%02d:%02d book flatten)" % tuple(p["pb_flatten"])
    flat = config.flatten_at(now, expiring=zero_dte)   # 7 Dec 2026: 15:40; an expiring contract stops at 15:30, so 15:25
    if reason is None and hmn >= config.mins(flat):
        reason = "TIME (%02d:%02d flatten)" % flat
    if reason is None and zero_dte and hmn >= config.mins(config.ZERO_DTE_FLATTEN):
        if not (o and o.get("delta") is not None and abs(o["delta"]) >= 0.9):
            reason = "TIME (0DTE 15:00)"
    # D-063: never decide on frozen data. Price-driven exits wait while the futures quote is
    # stale or the engine is in blackout; a triggered exit waits (up to EXIT_DEFER_MAX_S) for a
    # fresh quote on the held option.
    timed = bool(reason) and reason.startswith("TIME")
    if reason and not timed and blackout:
        reason = None                             # not a decision: the data is frozen or implausible
    if reason is None and pos.get("pending"):    # a triggered exit is committed even if price bounces
        reason = pos["pending"]["reason"]
        timed = reason.startswith("TIME")
        prem = reason if pos["pending"].get("prem") else None
    fut_age = ctx.get("fut_age")
    if p.get("spot_trail") and reason and "futures:" not in reason:
        fut_age = ctx.get("spot_age", fut_age)    # D-124: a spot-priced exit waits for fresh spot; the futures fallback does not
        if prem is not None and reason == prem:   # 24 Dec: nor does a premium stop, target or lock (until then an index
            fut_age = None                        # that was stale or not trusted left the position with no stop at all).
            # The option's own quote must still be fresh: that test is below and unchanged.
    if reason and not timed and (blackout or (fut_age is not None and fut_age > config.EXIT_FUT_STALE_S)):
        return None
    if reason and not timed:
        age = o.get("age") if o else None
        pend = pos.setdefault("pending", {"reason": reason, "since": ctx["now_s"], "trigger_px": px})
        if prem is not None and reason == prem:
            pend["prem"] = True
        try:                                      # 10 Nov (items 123-126): the position at the exit request
            _w5.hold_mark(pos, ctx, o, "exit_req")
        except Exception:                         # noqa: BLE001
            pass
        waited = ctx["now_s"] - pend["since"]
        if config.FILL_NEXT_PRINT:
            # D-126: fill on the first print that arrives AFTER the trigger (age < time since the trigger)
            fresh = _post_trigger_print(o, pend["since"], ctx["now_s"])
        else:
            fresh = age is not None and age <= config.EXIT_QUOTE_STALE_S
        if not fresh:
            if waited < config.EXIT_DEFER_MAX_S:
                return None
            pos["stale_exit"] = True
        pos["exit_fill_delay_s"] = round(waited, 2)      # 3 Nov: fill_delay_s stays the entry's wait
        pos["exit_trigger_px"] = pend.get("trigger_px")
        pos["exit_trigger_t"] = pend["since"]
    if reason and px is None:
        px = pos.get("last", pos["entry"])
        pos["stale_exit"] = True
    if reason and timed and (not o or o.get("age") is None or o["age"] > config.EXIT_QUOTE_STALE_S):
        pos["stale_exit"] = True                 # clock exits never wait, but a stale price is still flagged
    if reason:
        pos.pop("pending", None)
        return close_trade(book, ctx, px, reason, o)
    return None


def request_exit(book, ctx, reason, o=None):
    """D-126 for the council books (30 Oct): the strategy's exit is committed now and filled on the first print of the
    held option that arrives AFTER the trigger (at most EXIT_DEFER_MAX_S, then the last price, tagged stale_exit).
    Clock exits ("TIME ..." and, since 7 Nov, the strategy's own "COUNCIL TIME ...") fill at once. Returns the closed
    trade, or None while the fill is still pending."""
    pos = book.pos
    if pos is None:
        return None
    if not pos.get("pending"):
        pos["pending"] = {"reason": reason, "since": ctx["now_s"], "trigger_px": (o or {}).get("ltp")}
        try:                                      # 10 Nov (items 123-126): what the position looked like at the request
            _w5.hold_mark(pos, ctx, o or (ctx.get("by_key") or {}).get(pos["key"]), "exit_req")
        except Exception:                         # noqa: BLE001
            pass
    return try_fill_exit(book, ctx)


def try_fill_exit(book, ctx):
    """Complete a pending council exit (request_exit) with the same rules as check_exit's deferred fill."""
    pos = book.pos
    pend = pos.get("pending") if pos else None
    if not pend:
        return None
    o = (ctx.get("by_key") or {}).get(pos["key"])
    reason = pend["reason"]
    timed = reason.startswith(("TIME", "COUNCIL TIME"))   # 7 Nov (owner): a council clock exit fills at once too
    waited = ctx["now_s"] - pend["since"]
    bo = ctx.get("blackout") or {}
    blackout = bool(bo.get("on")) and not bo.get("exits_ok", False)
    px = o["ltp"] if o and o.get("ltp") else None
    if px and not blackout:
        pos["last"] = px
    if not timed:
        age = o.get("age") if o else None
        if config.FILL_NEXT_PRINT:
            fresh = _post_trigger_print(o, pend["since"], ctx["now_s"]) and not blackout
        else:
            fresh = age is not None and age <= config.EXIT_QUOTE_STALE_S and not blackout
        if not fresh:
            if waited < config.EXIT_DEFER_MAX_S:
                return None
            pos["stale_exit"] = True
        pos["exit_fill_delay_s"] = round(waited, 2)      # 3 Nov: fill_delay_s stays the entry's wait
        pos["exit_trigger_px"] = pend.get("trigger_px")
        pos["exit_trigger_t"] = pend["since"]
    if px is None:
        px = pos.get("last", pos["entry"])
        pos["stale_exit"] = True
    if timed and (not o or o.get("age") is None or o["age"] > config.EXIT_QUOTE_STALE_S):
        pos["stale_exit"] = True
    pos.pop("pending", None)
    return close_trade(book, ctx, float(px), reason, o)


def close_trade(book, ctx, px, reason, o=None):
    pos = book.pos
    true = None
    if pos.get("true_fill"):
        # 23 Dec (docs/179 F-01, F-18): a Conductor account sells its own whole quantity at order-book prices and pays
        # charges on both legs (apex/engine/truefill.py). `px` came in as the price the exit was decided or copied at.
        from . import truefill
        from .summit_entry import fees as _fees
        # "exit", pnl_pts, pnl_rs and ret_pct below keep their old meaning (the source's prices, before charges), so
        # every rule that reads the account's trades decides exactly as before. The MONEY is net_rs.
        paid = float(pos.get("fill_entry") or pos["entry"])
        sell_why = []
        sold, basis = truefill.sell(ctx, o, pos, px, sell_why)
        charge = float(pos.get("buy_fee") or 0.0) + _fees(pos["qty"], sold * pos["qty"], False, ctx["now_dt"].date())
        true = {"true_fill": True, "fill_exit": sold, "fill_out": basis, "fees_rs": round(charge, 2),
                "net_rs": round((sold - paid) * pos["qty"] - charge, 2),
                "unpriced": truefill.LTP in (pos.get("fill_in"), basis)}
        if basis != truefill.SWEEP:           # docs/181 section 2: say why the order book was not used
            true["fill_out_why"] = "; ".join(sell_why) or None
    pnl_pts = round(px - pos["entry"], 2)
    pnl_rs = round((px - pos["entry"]) * pos["qty"], 2)  # swept VWAP can have fractional paise
    # D-064: under all-in sizing the account earns the RETURN ON PREMIUM, not premium points
    ret_pct = round(100.0 * (px - pos["entry"]) / pos["entry"], 3) if pos["entry"] else 0.0
    book.capital = round(book.capital + (true["net_rs"] if true else pnl_rs), 2)   # 23 Dec: an account keeps the net
    try:                                      # 10 Nov (items 123-126): an exit with no request gets its snapshot here
        _w5.hold_mark(pos, ctx, o or (ctx.get("by_key") or {}).get(pos["key"]), "exit")
    except Exception:                         # noqa: BLE001
        pass
    t = ClosedTrade(pos)                      # 10 Nov (O2): later changes to it are seen by the save cache
    t.update({"exit": px, "exit_bid": (o or {}).get("bid"), "exit_ask": (o or {}).get("ask"),
              "time_out": ctx["now_dt"].strftime("%H:%M:%S"), "t_out": ctx["now_s"], "hold_s": ctx["now_s"] - pos["t_in"],
              "reason": reason, "pnl_pts": pnl_pts, "pnl_rs": pnl_rs, "ret_pct": ret_pct,
              "exit_quote_age": (o or {}).get("age"),
              "fut_out": _fx(ctx), "fut_out_ltp": ctx["fut"], "capital_after": book.capital,
              "phase_out": config.session_phase(ctx["now_dt"])})
    if true:
        t.update(true)
    if "depth_buy" in pos:
        from .summit_entry import fees, finite
        from .summit_net import depth_mark
        qty = pos["qty"]
        buy = pos["depth_buy"]
        sell = (depth_mark(ctx, o, pos, buy=False)
                if o and not pos.get("late_source_exit") and not pos.get("stale_exit") else None)
        day = ctx["now_dt"].date()
        t.update(depth_sell=sell, depth_net_estimate=None,
                 fee_estimate=round(fees(qty, pos["entry"]*qty, True, day) + fees(qty, px*qty, False, day), 2))
        if finite(buy) and buy > 0 and sell is not None:
            t["depth_net_estimate"] = round((sell-buy)*qty - fees(qty, buy*qty, True, day)
                                           - fees(qty, sell*qty, False, day), 2)
    if "funded" in pos:
        from . import summit_net
        t["funded"] = summit_net.sell(book, ctx, o, t)
    t.update(_exit_observers(pos, ctx, o))
    book.trades.append(t)
    book.pos = None
    book.last_exit_s = ctx["now_s"]          # D-109 cool-down
    if book.p.get("spot_dc") and pos.get("best_spot") is not None:   # D-116 one trade per swing
        book.ctl["swing_last"] = {"d": pos["dir"], "best": pos["best_spot"]}
    book.ctl.pop("reentry", None)
    trailed = str(reason).startswith(("TRAIL", "LOCK"))
    stopped = str(reason).startswith("STOP") and book.p.get("reentry_stop")
    if book.p.get("reentry") and not pos.get("fill") and (trailed or stopped or book.p.get("reentry_any")):
        # 27 Oct (owner): trailed out -> a re-entry is welcome, but cheaper, and stronger if within 10 min.
        # reentry_any (owner, 27 Oct night): ANY exit -> a same-direction re-entry within 10 min must be stronger
        # ("if it was not a stronger trigger than before, you may end up losing more often"); the cheaper-price
        # rule stays for trailing exits only (after a stop the premium is already below the entry).
        book.ctl["reentry"] = {"t": ctx["now_s"], "d": pos["dir"], "exit_px": px, "str": pos.get("trig_str"),
                               "unit": pos.get("trig_unit"), "strike": pos["strike"], "rr": pos["rr"],
                               "time": ctx["now_dt"].strftime("%H:%M:%S"), "trail": trailed,
                               "why": str(reason).split(" ")[0]}
    return t


# ── observers (C-18 / O-7, O-1, O-12, C-53): recorded only, never read by a decision ──
def _num(x):
    """A finite float, else None (NaN / None / junk never reach the record)."""
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def _trade_age(now_s, row):
    ltt = _num((row or {}).get("ltt"))
    now = _num(now_s)
    return round(now - ltt, 3) if (ltt and ltt > 0 and now is not None) else None


def _mid(row):
    bid, ask = _num((row or {}).get("bid")), _num((row or {}).get("ask"))
    return round((bid + ask) / 2.0, 4) if (bid and ask and bid > 0 and ask > 0) else None


def _entry_observers(ctx, opt):
    try:
        try:
            dte = (date.fromisoformat(str(opt.get("expiry"))) - ctx["now_dt"].date()).days   # calendar days
        except Exception:
            dte = None
        return {"trade_age_in": _trade_age(ctx.get("now_s"), opt), "mid_in": _mid(opt),
                "iv_rise_in": ctx.get("iv_rise_since_onset"), "iv_rise_interp_in": ctx.get("iv_rise_interp"),
                "dte_in": dte, "band_fallback": bool(opt.get("_fallback"))}
    except Exception:                                    # an observer must never block an entry
        return {}


def _exit_observers(pos, ctx, o):
    try:
        o = o or {}
        mid_in, mid_out = _num(pos.get("mid_in")), _mid(o)
        return {"trade_age_out": _trade_age(ctx.get("now_s"), o), "mid_out": mid_out,
                "iv_out": o.get("iv"), "delta_out": o.get("delta"),
                "ret_pct_mid": round(100.0 * (mid_out - mid_in) / mid_in, 3) if (mid_in and mid_out) else None}
    except Exception:                                    # an observer must never block an exit
        return {}


# ── persistence (C-43, C-99) ─────────────────────────────────────────────────
def _replace_retry(src, dst):
    """os.replace that waits out a Windows lock for up to _REPLACE_BUDGET_S (fsutil.replace). Re-raises if it
    never clears; the saver thread then tries the same state again."""
    fsutil.replace(src, dst, budget_s=_REPLACE_BUDGET_S)


_TRADE_JSON = {"day": None, "m": {}}     # id(closed trade) -> (the trade, its field count, its revision, its JSON text)
_BOOK_TRADES_CACHE = {"day": None, "m": {}}  # id(book) -> (book, key, tuple of immutable text pieces)
_BOOK_HEAD_CACHE = {"day": None, "m": {}}    # id(book) -> (book, head_key, prefix_json, scalars)
_BOOK_PHOTOS = {"day": None, "m": {}}        # flat observations for open and most recently closed positions
_CACHE_AUDIT = {"ptr": 0, "checked": 0, "stale": 0, "last": ""}
AUDIT_PER_SAVE = 2                       # cached trades re-serialised and compared on every save (rolling over the file)


def _trade_text(t, check=False, photos=None, book_id=None, latest=False):
    """9 Nov: a CLOSED trade's JSON text, serialised once. On 9 Nov (live) every save re-serialised every closed trade
    of every book with its ~400-field photograph (7.7 MB by 14:43); the engine stood still for 1 s per save at 09:30
    and 6-8 s from noon, exits filled that much late and every council entry lapsed (3-s fill window) after 12:05.
    The cache holds the trade itself (so an id is never reused).
    10 Nov (O2): the key is the field count AND the trade's revision (ClosedTrade counts every write), so a rewritten
    field is never served from the old text. check=True serialises regardless and counts a cached text that had
    gone stale without the key noticing (a nested change): that count is reported, and the text repaired."""
    if t.get("exit") is None or t.get("t_out") is None:
        return json.dumps(t, default=str)
    m = _TRADE_JSON["m"]
    c = m.get(id(t))
    rev = getattr(t, "_rev", None)
    hit = c is not None and c[0] is t and c[1] == len(t) and c[2] == rev
    if hit and not check:
        return c[3]
    # Audits must independently encode even the large trigger and hold fields.
    if check or photos is None or (type(t) is not dict and type(t) is not ClosedTrade):
        txt = json.dumps(t, default=str)
    else:
        # Keep one closed snapshot per book. Older history may also refer to
        # an already captured trigger, but never populates a cache per trade.
        previous = photos.get(book_id)
        key = (book_id, "closed")
        if latest:
            previous = photos.get(key, previous)
        if latest or (previous and previous[1] and id(t.get("weather_trig")) == previous[0]):
            txt = _snapshot_text(t, t, previous, photos, key if latest else None)
        else:
            txt = json.dumps(t, default=str)
    if check:
        _CACHE_AUDIT["checked"] += 1
        if hit and c[3] != txt:
            _CACHE_AUDIT["stale"] += 1
            _CACHE_AUDIT["last"] = f"{t.get('key')} {t.get('time_out')}"
    m[id(t)] = (t, len(t), rev, txt)
    return txt


def _scalar_text(value):
    # Default JSON uses repr for exact finite floats. Non-finite values
    # have different spellings and still use the encoder.
    if type(value) is float and math.isfinite(value):
        return repr(value)
    return json.dumps(value)


class _QueuedPhoto:
    """A large flat trigger, detached before the async save is handed off.

    The key and value tuples contain only exact immutable scalars. A job can
    be replaced, retried, or consumed after the book closes. The only write
    after capture is memoizing the deterministic string. A synchronous
    caller may independently compute that same string without waiting.
    """
    __slots__ = ("keys", "values", "text")

    def __init__(self, keys, values):
        self.keys, self.values, self.text = keys, values, None

    def render(self):
        if self.text is None:
            self.text = json.dumps(dict(zip(self.keys, self.values)))
        return self.text


class _SaveChunks:
    """Re-iterable on every writer retry, including a partial write."""
    __slots__ = ("parts",)

    def __init__(self, parts):
        self.parts = tuple(parts)

    def __iter__(self):
        for piece in self.parts:
            yield piece.render() if type(piece) is _QueuedPhoto else piece


def _flat_photo(photo, cached, *, defer=False):
    """Freeze only plain JSON scalars. Compare in order by identity, preserving
    numeric types, both zero signs and every change in key order."""
    if type(photo) is not dict:
        return None
    same_keys = (cached is not None and len(cached[0]) == len(photo)
                 and all(map(operator.is_, cached[0], photo)))
    if same_keys:
        current = iter(photo.values())
        matches = map(operator.is_, cached[1], current)
        if all(matches):
            pending = cached[2]
            if type(pending) is _QueuedPhoto and (not defer or pending.text is not None):
                return cached[0], cached[1], pending.render()
            return cached
        # all() consumed the first mismatch. The iterator's remaining length
        # is a hint only. Require a distinct, verified index for each mismatch
        # and a matching tail before editing any text. Re-encode broad changes.
        keys, values, text = cached
        if type(text) is _QueuedPhoto:
            # Do not pull unfinished work back onto the engine for sparse
            # edits. Recapture the complete new values without aliasing.
            if defer and text.text is None:
                return _flat_photo(photo, None, defer=True)
            text = text.render()
        changed = []
        # Patching a few more fields pays off only on a large photograph.
        limit = 6 if len(keys) >= 100 else 2
        for _ in range(limit):
            i = len(keys) - operator.length_hint(current) - 1
            if not 0 <= i < len(keys) or (changed and i <= changed[-1]):
                break
            value = photo[keys[i]]
            cls = type(value)
            if (value is values[i] or (value is not None and cls is not str
                    and cls is not int and cls is not float and cls is not bool)):
                break
            changed.append(i)
            if all(matches):
                for index in changed:
                    key = keys[index]
                    # Anchor at a field boundary so an escaped quote in a
                    # different key cannot match. Two Unicode keys (astral
                    # and surrogate pair) can still have identical encodings.
                    marker = json.dumps(key) + ": "
                    if not key.isascii() and text.count(marker) != 1:
                        break
                    marker = ("{" if index == 0 else ", ") + marker
                    old = marker + _scalar_text(values[index])
                    text = text.replace(old, marker + _scalar_text(photo[key]), 1)
                else:
                    return keys, tuple(photo.values()), text
                break
            # Two leading differences and a third mismatch usually mean a
            # new photograph. Avoid extra probes on distinct cold saves.
            if i == 1 and len(changed) == 2:
                break
    # Exact type identity matters here. An unusual metaclass can give a
    # mutable value's type the same hash and equality as a built-in type.
    for value in photo.values():
        cls = type(value)
        # Python may raise on decimal conversion of a huge integer. Keep
        # such failures on the caller, before anything enters the writer.
        if defer and cls is int and value.bit_length() > 2048:
            defer = False
        if cls is not float and value is not None and cls is not int and cls is not str and cls is not bool:
            return None
    if not same_keys and not all(map(operator.is_, map(type, photo), repeat(str))):
        return None
    keys = cached[0] if same_keys else tuple(photo)
    values = tuple(photo.values())
    return keys, values, _QueuedPhoto(keys, values) if defer else json.dumps(photo)


def _freeze_head(value, depth=0):
    """Save the structure and order of ordinary JSON containers. Keep only
    exact immutable scalars. Unknown types and deep trees are never reused."""
    if depth > 8:
        raise TypeError
    cls = type(value)
    if cls is dict:
        if not all(map(operator.is_, map(type, value), repeat(str))):
            raise TypeError
        keys, items = tuple(value), list(value.values())
    elif cls is list or cls is tuple:
        keys, items = None, list(value)
    else:
        raise TypeError
    children = []
    for i, item in enumerate(items):
        typ = type(item)
        if item is None or typ is int or typ is str or typ is float or typ is bool:
            continue
        children.append((keys[i] if keys is not None else i, _freeze_head(item, depth + 1)))
        items[i] = None
    return cls, keys, tuple(items), tuple(children)


def _matches_head(value, frozen):
    cls, keys, items, children = frozen
    if type(value) is not cls or len(value) != len(items):
        return False
    if keys is not None and not all(map(operator.is_, keys, value)):
        return False
    if children:
        value = value.copy() if keys is not None else list(value)
        for key, child in children:
            if not _matches_head(value[key], child):
                return False
            value[key] = None
    return all(map(operator.is_, items, value.values() if keys is not None else value))


def _open_parts(before, trigger, after, quote):
    """Insert only a finite float at a previously checked, unique marker."""
    if quote is not None:
        replacement = '"last": ' + repr(quote)
        before = before.replace('"last": null', replacement, 1)
        after = after.replace('"last": null', replacement, 1)
    return before, trigger[2], after


def _snapshot_text(obj, pos, cached, photos, slot, *, split=False, defer=False):
    """Capture a head or trade now, reusing only checked immutable pieces."""
    trig = pos.get("weather_trig")
    trigger = (_flat_photo(trig, cached[1] if cached else None, defer=defer and split and len(trig) >= 100)
               if type(trig) is dict and len(trig) >= 64 else None)
    marks = pos.get("weather_hold")
    holds = []
    if type(marks) is list and len(marks) >= 2:
        before = cached[2] if cached else ()
        for i, mark in enumerate(marks):
            frozen = _flat_photo(mark, before[i] if i < len(before) else None)
            if frozen is None:
                holds.clear()
                break
            holds.append(frozen)
    if not trigger and not holds:
        if slot is not None:
            photos.pop(slot, None)
        return json.dumps(obj, default=str)
    # Cold books can share checked photographs, never a cached head. Retire
    # the latter when any hold changes or the open position becomes a trade.
    own = photos.get(slot) if slot is not None else None
    cache_head = (split and trigger and slot is not None and
                  (not own or (len(own[2]) == len(holds) and all(map(operator.is_, own[2], holds)))))
    holds = tuple(holds)
    if slot is not None:
        photos[slot] = (id(trig), trigger, holds)
    # A custom key can compare equal to the requested field yet encode with
    # a different spelling, leaving just a nested marker for replace().
    if not all(map(operator.is_, map(type, pos), repeat(str))):
        return json.dumps(obj, default=str)
    shadow = pos.copy()
    if trigger:
        shadow["weather_trig"] = None
    if holds:
        shadow["weather_hold"] = None
    # The latest quote frequently changes by itself. The marker is checked
    # for uniqueness after inserting holds. JSON uses repr for finite floats.
    head = shadow if obj is pos else dict(obj, pos=shadow)
    quote = frozen = None
    if cache_head:
        last = shadow.get("last")
        if type(last) is float and math.isfinite(last):
            quote = last
            shadow["last"] = None
        if own and len(own) > 3:
            was_float, state, before, after = own[3]
            if was_float == (quote is not None) and _matches_head(head, state):
                photos[slot] = (id(trig), trigger, holds, own[3])
                return _open_parts(before, trigger, after, quote)
        else:
            try:
                frozen = _freeze_head(head)
            except TypeError:
                pass
        if frozen is None and quote is not None:
            shadow["last"], quote = quote, None
    # Do not invoke str() twice on custom values if a marker is ambiguous.
    try:
        text = json.dumps(head)
    except TypeError:
        return json.dumps(obj, default=str)
    # A duplicated marker in another nested field is ambiguous.
    if holds:
        if text.count('"weather_hold": null') != 1:
            return json.dumps(obj, default=str)
        text = text.replace('"weather_hold": null', '"weather_hold": [' + ", ".join(h[2] for h in holds) + "]", 1)
    if trigger:
        if text.count('"weather_trig": null') != 1:
            return json.dumps(obj, default=str)
        if split:
            # Keep large immutable trigger text as its own write chunk. Joining
            # it into a head only to slice and prefix it copies it several times.
            before, _, after = text.partition('"weather_trig": null')
            before += '"weather_trig": '
            if frozen is not None:
                if quote is not None and text.count('"last": null') != 1:
                    return json.dumps(obj, default=str)
                photos[slot] = (id(trig), trigger, holds, (quote is not None, frozen, before, after))
                return _open_parts(before, trigger, after, quote)
            return before, trigger[2], after
        text = text.replace('"weather_trig": null', '"weather_trig": ' + trigger[2], 1)
    return text


def _head_text(j, book_id, photos, previous=None, *, split=False, defer=False):
    pos = j.get("pos")
    if type(pos) is not dict:
        if book_id in photos:
            photos[book_id, "closed"] = photos.pop(book_id)[:3]
        return json.dumps(j, default=str)
    return _snapshot_text(j, pos, photos.get(book_id, previous), photos, book_id, split=split, defer=defer)


def _books_chunks(books, day, full=False, *, defer=False):
    """The books file in pieces, same content as json.dumps({name: book.to_json()}): closed trades come from the
    cache and nothing large is copied (the pieces go straight to the file). full=True serialises every trade afresh
    (the end-of-day and stop saves); otherwise AUDIT_PER_SAVE cached trades are re-checked, rolling through the file."""
    if _TRADE_JSON["day"] != day:
        _TRADE_JSON["day"], _TRADE_JSON["m"] = day, {}
    # A full audit can repair unreported nested writes without changing revision keys.
    # Retire the old book snapshots so a later ordinary save cannot undo its corrections.
    if full or _BOOK_TRADES_CACHE["day"] != day:
        _BOOK_TRADES_CACHE["day"], _BOOK_TRADES_CACHE["m"] = day, {}
    if full or _BOOK_HEAD_CACHE["day"] != day:
        _BOOK_HEAD_CACHE["day"], _BOOK_HEAD_CACHE["m"] = day, {}
    if full or _BOOK_PHOTOS["day"] != day:
        _BOOK_PHOTOS["day"], _BOOK_PHOTOS["m"] = day, {}
    photos = _BOOK_PHOTOS["m"]
    a0 = _CACHE_AUDIT["ptr"]
    a1 = a0 + AUDIT_PER_SAVE
    idx = 0
    out = ["{"]
    first = True
    bt_cache = _BOOK_TRADES_CACHE["m"]
    bh_cache = _BOOK_HEAD_CACHE["m"]
    previous = None
    pending = False
    for n, b in books.items():
        head_key = None
        # Only an actual flat position can use a cached flat header.
        # A malformed empty object from a restore must serialize as itself.
        if not full and b.pos is None:
            ctl = b.ctl
            sw, pbd, obd = ctl.get("swing_last"), ctl.get("pb_done"), ctl.get("orb_done")
            re, ow = ctl.get("reentry"), ctl.get("owner")
            nb, lapsed = ctl.get("nb"), ctl.get("lapsed_signals")   # lapsed: replaced, never changed in place
            if not (isinstance(sw, (dict, list, set)) or isinstance(pbd, (dict, list, set))
                    or isinstance(obd, (dict, list, set)) or isinstance(re, (dict, list, set))
                    or isinstance(ow, (dict, list, set)) or isinstance(nb, (dict, list, set))):
                head_key = (n, first, b.name, id(b.p), len(b.p), b.day,
                            id(b.fired_episodes), len(b.fired_episodes))
                # Equality alone aliases 1, True, 1.0 and both zero signs.
                scalars = (b.capital, getattr(b, "last_exit_s", None), sw, pbd, obd, re, ow, nb, lapsed)
        hc = bh_cache.get(id(b)) if head_key is not None else None
        if (hc is not None and hc[0] is b and hc[1] == head_key
                and all(map(operator.is_, hc[3], scalars))):
            out.append(hc[2])
            trades = b.trades or []
        else:
            j = b.to_json()
            trades = j.pop("trades", None) or []
            # Open positions can hold shallow copies of the same observation.
            # On a cold book try the preceding open snapshot. _flat_photo still
            # verifies every key and value by identity, in iteration order.
            head = (json.dumps(j, default=str) if full else
                    _head_text(j, id(b), photos, previous, split=head_key is None, defer=defer and not full))
            start = ("" if first else ", ") + json.dumps(n) + ": "
            if type(head) is tuple:
                previous = photos.get(id(b))
                before, trigger, after = head
                pending = pending or type(trigger) is _QueuedPhoto
                out.extend((start + before, trigger))
                prefix = after[:-1] + ', "trades": ['
            else:
                prefix = start + (head[:-1] + ", " if len(head) > 2 else "{") + '"trades": ['
            if head_key is not None:
                bh_cache[id(b)] = (b, head_key, prefix, scalars)
            out.append(prefix)
        first = False
        nt = len(trades)
        if nt:
            tr_key = None
            if not full and (idx + nt <= a0 or idx >= a1):
                try:
                    tr_key = tuple(map(_TOKEN, trades))
                except AttributeError:
                    tr_key = None
            if tr_key is not None:
                c = bt_cache.get(id(b))
                if c is not None and c[0] is b and c[1] == tr_key:
                    out.extend(c[2])
                    out.append("]}")
                    idx += nt
                    continue
            parts = []
            for k, t in enumerate(trades):
                if k:
                    parts.append(", ")
                parts.append(_trade_text(t, full or a0 <= idx < a1, photos, id(b), k == nt - 1))
                idx += 1
            # Keep references to the already frozen strings, even on audit and revision misses.
            if not full:
                try:
                    save_key = tuple(map(_TOKEN, trades))
                    bt_cache[id(b)] = (b, save_key, tuple(parts))
                except AttributeError:
                    pass
            out.extend(parts)
        out.append("]}")
    out.append("}")
    _CACHE_AUDIT["ptr"] = a1 if a1 < idx else 0
    return _SaveChunks(out) if pending else out


def _books_text(books, day, full=False):
    return "".join(_books_chunks(books, day, full))


_WRITE_CLOCK = threading.local()  # direct saves and the worker can overlap


def _write_stamp():
    try:
        return time.perf_counter()
    except Exception:
        return None  # Ignore a missing diagnostic, including around the mandatory fsync.


def _write_tmp(path, chunks, suffix=".tmp"):
    """Write and flush the complete snapshot. Only live commits request phase timestamps."""
    tmp = path + suffix
    record = getattr(_WRITE_CLOCK, "record", False)
    data = isinstance(chunks, (bytes, bytearray))
    options = {} if data else {"encoding": "utf-8", "newline": "\n"}
    with open(tmp, "wb" if data else "w", buffering=1024 * 1024, **options) as f:
        if record:
            opened = _write_stamp()
        if data:
            f.write(chunks)
        else:
            f.writelines(chunks)
        if record:
            written = _write_stamp()
        f.flush()
        if record:
            flushed = _write_stamp()
        if not config.REPLAY_FAST:
            os.fsync(f.fileno())
        if record:
            _WRITE_CLOCK.times = opened, written, flushed, _write_stamp()
    return tmp


def _write_books(path, chunks):
    _replace_retry(_write_tmp(path, chunks), path)


class _Saver:
    """9 Nov: the engine's in-session saves. The engine captures immutable pieces. This thread formats any deferred
    scalar observations, writes the file, flushes, fsyncs and replaces. Latest wins: a newer save replaces one still waiting.

    10 Nov (docs/38 O3), three faults removed:
    1. a save that FAILED was dropped and flush() then said "idle": the failed state is now kept and written again
       (0.5 s, 1 s ... 5 s apart) until it is on disk or a newer state replaces it; flush() is true only when every
       requested state is on disk;
    2. the engine's direct save (stop, end of day) and this thread wrote the same .tmp file: each now has its own
       temporary file, and the final replace is taken one at a time (wlock);
    3. an older state could land after a newer one: every save carries a generation and one older than what is
       already on disk for that file is thrown away, never written over it."""

    def __init__(self):
        self.cv = threading.Condition()
        self.wlock = threading.Lock()        # one replace at a time, with the generation check
        self.job = None                      # (generation, path, chunks) waiting for the thread
        self.busy = False
        self.thread = None
        self.gen = 0                         # generations handed out
        self.on_disk = {}                    # path -> generation on disk
        self.commits = 0
        self.errors = 0
        self.fails_row = 0
        self.last_error = ""
        self.last_ms = None
        self.last_ok_t = None
        self._measure_writes = os.environ.get("APEX_LAUNCH_MODE") == "live" and not config.REPLAY_FAST
        self._write_summary = None
        self.pending_t = None                # monotonic time of the oldest state not yet on disk

    def _next(self):
        self.gen += 1
        if self.pending_t is None:
            self.pending_t = time.monotonic()
        return self.gen

    def put(self, path, chunks):
        with self.cv:
            self.job = (self._next(), path, chunks)
            if self.thread is None or not self.thread.is_alive():
                self.thread = threading.Thread(target=self._run, name="BooksSaver", daemon=True)
                self.thread.start()
            self.cv.notify_all()

    def commit(self, gen, path, chunks, suffix):
        """Write one state and put it in place unless a newer one is already there. True if this state (or a newer
        one) is on disk afterwards. Raises what the write raises."""
        t0 = time.perf_counter()
        if self.on_disk.get(path, 0) > gen:
            return True
        if self._measure_writes:
            _WRITE_CLOCK.record, _WRITE_CLOCK.times = True, None
        try:
            tmp = _write_tmp(path, chunks, suffix)
        finally:
            if self._measure_writes:
                _WRITE_CLOCK.record = False
        if self._measure_writes:
            closed = _write_stamp()
        with self.wlock:
            if self._measure_writes:
                locked = _write_stamp()
            if self.on_disk.get(path, 0) > gen:          # a newer state landed while this one was being written
                try:
                    os.remove(tmp)
                except OSError:
                    pass
                return True
            _replace_retry(tmp, path)
            self.on_disk[path] = gen
        detail = None
        if self._measure_writes and _WRITE_CLOCK.times is not None:
            try:
                ended = _write_stamp()
                stamps = (t0, *_WRITE_CLOCK.times, closed, locked, ended)
                names = ("open", "write", "flush", "fsync", "close", "lock", "replace")
                detail = {key: round((b - a) * 1000, 3)
                          for key, a, b in zip(names, stamps, stamps[1:])}
                detail.update(total=round((ended - t0) * 1000, 3), generation=gen,
                              completed_at=time.time(), direct=suffix == ".tmp.sync")
            except Exception:
                detail = None  # A measurement cannot turn a committed generation into a failed save.
        with self.cv:
            self.commits += 1
            self.fails_row = 0
            self.last_ms = (time.perf_counter() - t0) * 1000.0
            self.last_ok_t = time.monotonic()
            if detail is not None:
                info = self._write_summary
                if info is None:
                    info = self._write_summary = {"n": 0, "over100": 0, "worst_ms": detail}
                info["n"] += 1
                info["over100"] += int(detail["total"] > 100)
                if detail["total"] > info["worst_ms"]["total"]:
                    info["worst_ms"] = detail
            if self.job is None:
                self.pending_t = None
            self.cv.notify_all()
        return True

    def completed_writes(self):
        """Detach this interval's successful commits without waiting for the filesystem lock."""
        with self.cv:
            summary, self._write_summary = self._write_summary, None
        return summary or {"n": 0, "over100": 0, "worst_ms": None}

    def _run(self):
        while True:
            with self.cv:
                while self.job is None:
                    self.cv.wait()
                job, self.job, self.busy = self.job, None, True
            wait = 0.0
            try:
                self.commit(job[0], job[1], job[2], ".tmp")
            except Exception as e:                       # never dies, and never forgets the state it could not write
                with self.cv:
                    self.errors += 1
                    self.fails_row += 1
                    self.last_error = f"{type(e).__name__}: {e}"
                    if self.job is None and self.on_disk.get(job[1], 0) < job[0]:
                        self.job = job                   # nothing newer arrived: this state is tried again
                    wait = min(0.5 * self.fails_row, 5.0)
            finally:
                with self.cv:
                    self.busy = False
                    self.cv.notify_all()
            if wait:
                time.sleep(wait)

    def supersede(self, path):
        """The caller is about to write a newer state of path itself: take its generation and drop the queued one."""
        with self.cv:
            gen = self._next()
            if self.job is not None and self.job[1] == path:
                self.job = None
            self.cv.notify_all()
            return gen

    def flush(self, timeout=30.0):
        """Wait until every requested state is on disk. False if that did not happen in time (a write still running,
        or failing: see status())."""
        end = time.monotonic() + timeout
        with self.cv:
            while self.job is not None or self.busy:
                left = end - time.monotonic()
                if left <= 0:
                    return False
                self.cv.wait(min(left, 0.25))
        return True

    def status(self):
        with self.cv:
            now = time.monotonic()
            lag = (1 if self.job is not None else 0) + (1 if self.busy else 0)
            return {"requested": self.gen, "commits": self.commits, "lag": lag,
                    "pending_s": round(now - self.pending_t, 1) if (lag and self.pending_t is not None) else 0.0,
                    "errors": self.errors, "fails_row": self.fails_row, "last_error": self.last_error or None,
                    "last_ms": round(self.last_ms, 1) if self.last_ms is not None else None,
                    "last_ok_age_s": round(now - self.last_ok_t, 1) if self.last_ok_t is not None else None,
                    "cached": len(_TRADE_JSON["m"]), "audited": _CACHE_AUDIT["checked"],
                    "stale_fixed": _CACHE_AUDIT["stale"], "stale_last": _CACHE_AUDIT["last"] or None}


_SAVER = _Saver()


def save_books(books, day, full=False):
    """Write the books file now and return only when it is on disk (atomic: its own temporary file, fsync, replace).
    It does not wait for the background writer: it takes a newer generation, so whatever that thread is writing is
    discarded if it finishes later. full=True serialises every closed trade afresh (end of day, stop). Raises if
    the write fails."""
    path = os.path.join(config.PAPER_DIR, f"{day}.json")
    chunks = _books_chunks(books, day, full)
    gen = _SAVER.supersede(path)
    _SAVER.commit(gen, path, chunks, ".tmp.sync")
    return True


def save_books_async(books, day):
    """Freeze now. The existing writer formats large cold scalar observations and commits the file."""
    if config.REPLAY_FAST:
        return save_books(books, day)
    _SAVER.put(os.path.join(config.PAPER_DIR, f"{day}.json"), _books_chunks(books, day, defer=True))


def save_flush(timeout=30.0):
    """Wait until every requested save is on disk. True if it got there; False = still writing or failing."""
    return _SAVER.flush(timeout)


def completed_writes():
    return _SAVER.completed_writes()


def save_status():
    """What the saver has done and what it still owes (the engine logs it every minute and shows it on the dashboard)."""
    return _SAVER.status()


def clean_stale_tmp(min_age_s=60.0):
    """10 Nov: remove temporary books files a killed process left behind (9 Nov: a second Ctrl+C killed the engine
    inside its stop save and a torn 2026-11-09.json.tmp stayed on disk). Only files older than min_age_s, and never
    while this process has a write of its own in flight. Returns one line per file removed, for the log."""
    notes = []
    with _SAVER.cv:
        if _SAVER.job is not None or _SAVER.busy:
            return notes
        try:
            names = os.listdir(config.PAPER_DIR)
        except OSError:
            return notes
        now = time.time()
        for n in names:
            if not (n.endswith(".json.tmp") or n.endswith(".json.tmp.sync")):
                continue
            p = os.path.join(config.PAPER_DIR, n)
            try:
                st = os.stat(p)
                if now - st.st_mtime < min_age_s:
                    continue
                os.remove(p)
                notes.append(f"removed a leftover temporary books file {n} ({st.st_size:,} bytes, written "
                             f"{time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(st.st_mtime))}): an earlier run was "
                             f"killed while saving; the books file itself was never touched by it")
            except OSError:
                continue
    return notes


def _quarantine(path):
    """Move a bad books file aside so the next save cannot overwrite the evidence. Returns the new name."""
    base = f"{path}.corrupt-{time.strftime('%Y%m%d-%H%M%S')}-{os.getpid()}"
    bad, k = base, 1
    while os.path.exists(bad):                           # never overwrite earlier evidence
        bad, k = f"{base}-{k}", k + 1
    try:
        _replace_retry(path, bad)
        return bad
    except Exception:
        try:                                             # cannot move it: at least keep a copy
            import shutil
            shutil.copyfile(path, bad)
            return bad
        except Exception:
            return None


def load_books(day, *, strict=False):
    global LAST_LOAD_ERROR, LAST_LOAD_NOTE
    LAST_LOAD_ERROR = LAST_LOAD_NOTE = ""
    if not save_flush():                                 # 9 Nov: never read behind this process's own pending write
        st = save_status()                               # 10 Nov (O3): and say so when that write has not landed
        if strict:
            raise RuntimeError("Cannot resume four accounts with an outstanding book save")
        LAST_LOAD_NOTE = (f"books {day}.json read while a save of this process was not yet on disk "
                          f"(lag {st['lag']}, last error {st['last_error']}): the file may be one save behind")
    path = os.path.join(config.PAPER_DIR, f"{day}.json")
    if not os.path.exists(path):
        return None
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        return {n: Book.from_json(v) for n, v in d.items()}
    except Exception as e:
        if strict:
            raise RuntimeError(f"Cannot read {day} paper accounts. Original file retained") from e
        bad = _quarantine(path)
        LAST_LOAD_ERROR = (f"paper books {day}.json unreadable ({type(e).__name__}: {e}); "
                           f"kept as {os.path.basename(bad) if bad else 'NOT MOVED'}; starting fresh books")
        return None


def write_trades_csv(book, day):
    import csv
    path = os.path.join(config.PAPER_DIR, f"trades_{day}.csv")
    cols = ["time_in", "time_out", "rr", "strike", "expiry", "lots", "qty", "entry", "exit",
            "pnl_pts", "ret_pct", "pnl_rs", "capital_after", "reason", "ep_type", "regime", "gap", "stale_exit", "why",
            "entry_bid", "entry_ask", "exit_bid", "exit_ask", "fut_in", "fut_out", "hold_s",
            # C-100: analysis columns, appended so the existing order is unchanged
            "episode", "delta_in", "iv_in", "iv_out", "delta_out", "trade_age_in", "trade_age_out",
            "mid_in", "mid_out", "ret_pct_mid", "stop_fut", "peak_pts", "exit_quote_age", "band_fallback",
            "spot_in", "best_spot", "stop_spot",                   # D-124: the spot books' stop path
            "lock_armed", "lock_armed_at", "lock_floor", "best_prem",            # D-127: the profit lock
            "trigger_ltp", "fill_delay_s", "fill_slip", "exit_trigger_px",      # D-126: next-print fills
            "exit_fill_delay_s",                                                 # 3 Nov: the exit's own wait
            # 23 Dec (docs/179 F-01): an account's order-book fills; blank for a source book and for earlier days
            "fill_entry", "fill_exit", "fill_in", "fill_out", "fees_rs", "net_rs", "unpriced",
            # 23 Dec (docs/181 section 2): why a leg was not priced through the order book, and the buy quote's age
            "fill_in_why", "fill_out_why", "fill_in_age",
            # 25 Dec (docs/193): the price on offer at the signal, and how far it had moved by the purchase
            "trigger_bid", "trigger_ask", "trigger_quote_age", "ask_slip"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for t in book.trades:
            w.writerow(t)
    return path
