"""mem_brk (16 Dec 2026, shadow, owner: "Build shadow book"): the owner's "memory break" - an option that fell hard in
the previous session and, in the first five minutes of today, closes a minute back over the top of that fall on
heavy volume. The owner's words: "as and when their highest price is crossed by a sufficient margin with good
volumes, it exploded upwards ... this is where the sellers are in actual panic".

The level (written each night by research/conductor/fall_levels.py into data/learning/fall_levels.json), per contract
of today's weekly, from the PREVIOUS session's minute highs and lows of the last traded price:
  the largest fall from a minute high to a later minute low, 30 % or more; TOP = that high; the option did not trade
  back to TOP later that session; VF = contracts traded per minute while it fell.
On the day after expiry the previous session's facts are the new week's contracts, which the feed records every day.

Rule, at the last second of each of the first five minutes (rows 59, 119, 179, 239, 299; read up to 5 s late if the
engine skipped that second; rows <= i only):
  a contract TRIGGERS when its last traded price is at or over TOP and its traded quantity today, per minute, is
  5 x VF or more. The side with more triggered contracts is bought (a tie buys nothing); the strike is the triggered
  contract nearest the money whose |delta| is 0.50 or more (the owner's ATM/ITM rule, enforced by the adapter too).
  ONE trade a day. No entry after 09:20.
Exit (the owner: "Keep a strict stop loss of 10 % as and when the price crosses 15%"; my reading, told to the owner):
  sold when the bid is 10 % under the entry; once the bid has been 15 % over it, sold when the bid is back to
  +10 %; sold after 60 minutes. All-in, as every book.

Evidence (research/setups16dec, memory owner-memory-break-avwap-setups), stated whole because it is mixed:
  two years of real option minute bars (492 sessions): 343 contracts on 88 days, 61 % reached +10 % first and 31 %
  -10 % first, +6.0 % a contract with this exit; first trigger per day and side: 88 trades, +6.9 %.
  AGAINST: 46 of the 88 days were up and 33 lost about 10 %; the first half of 2026 lost (-2.0 % a contract, 8 of 23
  days up); on the 40 recorded sessions with real bid and ask, 6 days up and 7 down; bought on the first tick instead
  of the minute close it loses; after 09:20 or under 5 x volume it is no better than a no-reason purchase.
A shadow book in no pool: it trades on paper beside the others and the account never sees it."""
import json
import os
import sys
from datetime import date, timedelta

from ... import config

PATH = os.path.join(config.LEARN_DIR, "fall_levels.json")
N = dict(LAST_MIN=4, VOL_X=5.0, SL=0.10, ARM=0.15, LOCK=0.10, HOLD_S=3600, MIN_DELTA=0.50, MAX_AGE_DAYS=4, MIN_PX=10.0, LATE_S=5)


def _say(msg):
    """One line in the engine's log, only inside a running engine (a test or a study prints nothing)."""
    if "apex.engine_main" not in sys.modules and not str(getattr(sys.modules.get("__main__"), "__file__", "")).endswith("engine_main.py"):
        return
    try:
        from ...engine_main import log
        log(msg)
    except Exception:
        pass


def prev_session(day):
    """The trading day before `day` by the NSE calendar (weekends and config.NSE_HOLIDAYS), or None."""
    try:
        d = date.fromisoformat(str(day))
    except ValueError:
        return None
    for _ in range(15):
        d -= timedelta(days=1)
        if config.is_trading_day(d):
            return d.isoformat()
    return None


def block_for(day, expiry, path=None):
    """(block, why): the nightly file's block for session `day` of weekly `expiry` (levels and AVWAP facts made from
    the session before it); None with the reason when it cannot be trusted. 17 Dec: the block must be made from the
    trading day immediately before `day`. A nightly that did not run used to leave a block up to four days old in
    use, which is another session's fall, not yesterday's."""
    try:
        with open(PATH if path is None else path, encoding="utf-8") as fh:
            J = json.load(fh)
    except (OSError, ValueError):
        return None, "no nightly fall-levels file"
    if not isinstance(J, dict):
        return None, "nightly fall-levels file unreadable"
    b = (J.get("days") or {}).get(str(day))
    if not isinstance(b, dict):
        b = J.get("next")
    if not isinstance(b, dict):
        return None, "no fall levels for this day"
    asof, want = str(b.get("asof") or ""), prev_session(day)
    if want is None:
        return None, f"cannot tell the session before {day}"
    if asof != want:
        return None, (f"last night's figures are missing: the nightly file stops at {asof or 'no session'}, "
                      f"the session before {day} is {want}")
    if str(b.get("expiry")) != str(expiry):
        return None, f"the nightly file is for expiry {b.get('expiry')}, today's weekly is {expiry}"
    return b, None


def levels_for(day, expiry, path=None):
    """({(strike, rr): {"H", "vf", "fall"}}, why): the fall levels of `expiry`'s contracts for session `day`, made
    from the session before it; None with the reason when there are none to trust."""
    b, why = block_for(day, expiry, path)
    if b is None:
        return None, why
    out = {}
    for key, v in (b.get("levels") or {}).items():
        try:
            k, rr = key.split("|")
            H, vf = float(v["H"]), float(v["vf"])
            fall = float(v.get("fall") or 0.0)
        except (ValueError, KeyError, TypeError, AttributeError):
            continue
        if rr in ("CE", "PE") and H >= N["MIN_PX"] and vf > 0 and H == H and vf == vf:
            out[(int(float(k)), rr)] = {"H": H, "vf": vf, "fall": fall}
    return out, (None if out else "no contract fell 30 % in the session before")


def triggers(i, D, lv):
    """[(strike, rr, last, volume multiple, |delta|)] of the contracts over their TOP on 5 x volume at row i."""
    out = []
    mins = (i + 1) / 60.0
    for (k, rr), L in lv.items():
        j = D.col.get((k, rr))
        if j is None:
            continue
        px, q = float(D.ltp[i, j]), float(D.ttq[i, j])
        if not (px >= L["H"] and q > 0):
            continue
        x = q / mins / L["vf"]
        if x >= N["VOL_X"]:
            d = float(D.delta[i, j])
            out.append((k, rr, px, x, abs(d) if d == d else float("nan")))
    return out


class Strategy:
    PATH = None                                           # a test may point this at its own file
    ONE_A_DAY = True                                      # the adapter marks the day done when the book has a closed trade
    traded_today = False                                  # ... by setting this (a new Strategy is made each day)
    p = {"sl": N["SL"], "hold": N["HOLD_S"]}              # the dashboard's rule band reads these

    def _reset(self, D):
        self._day = D.day
        self.lv, self.why = levels_for(D.day, D.expiry, self.PATH)
        self.done = False                                 # one trade a day
        self.seen = -1                                    # the last minute judged
        self.asked = None                                 # the row of a BUY the adapter has not turned into a position
        self.log = []                                     # (row, side or None, strike or None, note)
        if self.lv:
            _say(f"mem_brk: {len(self.lv)} contracts of {D.expiry} carry a fall top from {prev_session(D.day)}; "
                 f"it may buy once, at a minute close up to 09:20")
        else:
            _say(f"mem_brk: no trade possible today: {self.why}")

    def _note(self, i, side, strike, note):
        self.log.append((int(i), side, strike, note))
        hm = 9 * 3600 + 15 * 60 + int(i)
        _say(f"mem_brk {hm // 3600:02d}:{hm % 3600 // 60:02d}:{hm % 60:02d}: {note}")

    def _floor(self, e, g, dte0):
        return (e * (1.0 + N["LOCK"]), "LOCK +10 %") if g >= N["ARM"] else (None, None)

    def on_second(self, i, D, pos):
        if getattr(self, "_day", None) != D.day:
            self._reset(D)
        if pos is not None:
            self.done, self.asked = True, None            # also after a restart while holding
            e = float(pos["entry"])
            bid = float(D.bid[i, pos["j"]])
            if bid == bid and bid > 0:
                if bid <= e * (1.0 - N["SL"]):
                    return ("SELL", f"MEMORY BREAK stop: bid {bid:.2f} is 10 % under {e:.2f}")
                if float(pos.get("peak_bid") or 0.0) >= e * (1.0 + N["ARM"]) and bid <= e * (1.0 + N["LOCK"]):
                    return ("SELL", f"MEMORY BREAK lock: touched +15 %, bid {bid:.2f} back to +10 %")
            if i - int(pos["i_in"]) >= N["HOLD_S"]:
                return ("SELL", "MEMORY BREAK time: 60 minutes")
            return None
        if self.done or self.traded_today or not self.lv:
            return None
        if self.asked is not None:                        # 17 Dec: the adapter did not buy (quote stale, its own delta
            self._note(i, None, None, "the signal was not filled (stale quote, delta under 0.50, blackout or no print in time); "
                                      "the next minute close may signal again")       # reading, a blackout) or the fill lapsed
            self.asked = None
        m = (i + 1) // 60 - 1                             # the minute that has just closed
        if m > N["LAST_MIN"]:
            self.done = True
            if not self.log:
                self._note(i, None, None, "no contract closed a minute over its fall top on 5 x volume by 09:20; no trade today"
                           if self.seen >= 0 else "the engine started after 09:20; no trade today")
            return None
        if m < 0 or m <= self.seen or (i + 1) % 60 > N["LATE_S"]:
            return None                                   # the close second, or up to LATE_S after it if that second was skipped
        self.seen = m
        t = triggers(i, D, self.lv)
        if not t:
            return None
        nc, np_ = sum(1 for x in t if x[1] == "CE"), sum(1 for x in t if x[1] == "PE")
        if nc == np_:
            self._note(i, None, None, f"tie: {nc} calls and {np_} puts over their tops; nothing bought")
            return None
        side = "CE" if nc > np_ else "PE"
        ok = [x for x in t if x[1] == side and x[4] >= N["MIN_DELTA"]]
        if not ok:
            self._note(i, side, None, f"{max(nc, np_)} {side} over their tops, none with delta 0.50 or more; nothing bought")
            return None
        k, rr, px, x, d = min(ok, key=lambda r: r[4])     # nearest the money
        self.asked = int(i)                               # NOT done yet: the day is done only once a position exists
        L = self.lv[(k, rr)]
        self._note(i, side, int(k), f"signal {k} {rr} at {px:.2f}, top {L['H']:.2f}, volume {x:.1f}x, {max(nc, np_)} contracts with it")
        return ("BUY", int(k), rr, f"MEMORY BREAK {rr}: {k} at {px:.2f} over yesterday's fall top {L['H']:.2f} "
                                    f"(fell {100 * L['fall']:.0f} %), volume {x:.1f}x, {max(nc, np_)} contracts with it")
