"""mem_day (30 Dec 2026, shadow): the owner's "memory break" as the owner described it, all day. The older mem_brk book
is a narrowed version (first five minutes, yesterday's fall only) and stays beside it for comparison.

The owner's words (16 Dec): the number of red candles does not matter, the LENGTH of the fall and the VOLUME do; the
explosion starts "somewhere around red run's top plus 10-15 percent" on volume "multi folds" of the fall's; it can come
the same day or within 2-3 days, the fresher the better; calls as well as puts; read the proof on any strike, trade the
at-the-money one. Exit: "a strict stop loss of 10 % as and when the price crosses 15 %".

Rules, fixed before the first test:
  FALL     30 % or more on one contract, from a minute high to a later minute low of the last traded price. A new fall
           may start once the price is 30 % off its low. TOP = the high it fell from. VF = contracts traded per minute
           while it fell. Falls of today are found live; those of the last three sessions come from the nightly file
           (data/learning/fall_levels.json), only if no session since then traded back to the top.
  SIGNAL   at a minute's close: the last price is at or over 1.20 x TOP (30 Dec night, the owner: "after 15-20 % minimum";
           it was 1.10), the close before it was under, and that minute
           traded 3 x VF or more. A fall is used once.
  BUY      the side with more contracts signalling (a tie buys nothing); the contract nearest the money of that side
           with |delta| 0.50 or more, whichever strike gave the signal. Any time of day until five minutes before the
           council's forced sale. No limit on the number of trades; one position at a time.
  SELL     the bid 10 % under the entry; once the bid has been 3 % over it, the bid 2 points under its best since the
           purchase (best +3 % sells at +1 %, best +20 % at +18 %). No time limit. 30 Dec night, the owner: the book
           loses "if you are not tightly trailing after going into a profit"; it was +15 % back to +10 %, and 42 of
           its 77 losers on the tape had been 3 % up first.

Evidence against it, known before it was built (memory owner-memory-break-avwap-setups): on two years of minute bars and
40 recorded days a crossing after 10:00 did no better than a purchase for no reason. It is on paper so that the
owner's own setup has its own record. In no pool; the account never sees it."""
import json

import numpy as np

from .. import enginelog
from . import mem_brk as MB

N = dict(FALL=0.30, NEWLEG=0.30, OVER=1.20, VOL_X=3.0, SL=0.10, TRAIL_FROM=0.03, TRAIL_GIVE=0.02, MIN_DELTA=0.50, MIN_PX=10.0,
         LATE_S=5, SESSIONS=3, LAST=15 * 60 + 15, LAST_EXPIRY=14 * 60 + 55)


def trail(g):
    """The gain the trade is now held to, given its best gain so far; None before it has been 3 % up."""
    return g - N["TRAIL_GIVE"] if g >= N["TRAIL_FROM"] - 1e-9 else None


def old_levels(day, expiry, path=None):
    """({(strike, rr): [{"H", "vf", "fall", "from"}]}, why): the unbroken falls of the last three sessions."""
    b, why = MB.block_for(day, expiry, path)
    if b is None:
        return {}, why
    try:
        with open(MB.PATH if path is None else path, encoding="utf-8") as fh:
            days = json.load(fh).get("days") or {}
    except (OSError, ValueError, AttributeError):
        days = {}
    out, highs = {}, []                                    # highs: of the sessions after the block being read
    for n in range(N["SESSIONS"]):
        asof = str(b.get("asof"))
        for key, v in (b.get("levels") or {}).items():
            try:
                k, rr = key.split("|")
                H, vf, fall = float(v["H"]), float(v["vf"]), float(v.get("fall") or 0.0)
            except (ValueError, KeyError, TypeError, AttributeError):
                continue
            if rr not in ("CE", "PE") or not (H >= N["MIN_PX"] and vf > 0):
                continue
            if any(h.get(key) is None or float(h[key]) >= H for h in highs):
                continue                                   # it came back to its top since, or that session is not known
            out.setdefault((int(float(k)), rr), []).append({"H": H, "vf": vf, "fall": fall, "from": asof})
        if not isinstance(b.get("high"), dict):
            break                                          # a file written before 30 Dec: yesterday's falls only
        highs.append(b["high"])
        b = days.get(asof)
        if not isinstance(b, dict) or str(b.get("expiry")) != str(expiry) or str(b.get("asof")) != MB.prev_session(asof):
            break
    return out, None


class Leg:
    """One contract's falls today, minute by minute."""
    __slots__ = ("top", "vsum", "n", "low", "lv")

    def __init__(self):
        self.top, self.vsum, self.n, self.low, self.lv = 0.0, 0.0, 0, None, None

    def _start(self, hi, mv):
        self.top, self.vsum, self.n, self.low, self.lv = hi, mv, 1, None, None

    def add(self, hi, lo, mv):
        """Take one closed minute; the new fall it completes, or None."""
        if hi > self.top or (self.lv is not None and hi >= (1.0 + N["NEWLEG"]) * self.low):
            self._start(hi, mv)                            # a new high, or a bounce that starts a new leg
            return None
        self.vsum += mv
        self.n += 1
        if self.top < N["MIN_PX"] or lo > (1.0 - N["FALL"]) * self.top or (self.low is not None and lo >= self.low):
            return None
        self.low = lo
        vf = self.vsum / self.n
        if vf <= 0:
            return None
        if self.lv is None:
            self.lv = {"H": self.top, "vf": vf, "fall": 1.0 - lo / self.top, "from": "today"}
            return self.lv
        self.lv["vf"], self.lv["fall"] = vf, 1.0 - lo / self.top     # the same fall, deeper
        return None


class Strategy:
    PATH = None                                            # a test may point this at its own file
    p = {"sl": N["SL"], "hold": None}                      # the dashboard's rule band reads these

    def _reset(self, D):
        self._day = D.day
        self.lv, self.why = old_levels(D.day, D.expiry, self.PATH)
        self.n_old = sum(len(v) for v in self.lv.values())
        self.legs = {}
        self.done = -1                                     # the last minute taken in
        self.prev = {}                                     # each contract's last minute close
        self.asked = None
        self.log = []                                      # (row, side or None, strike or None, note)
        self._restore(D)
        enginelog.say(f"mem_day: {self.n_old} unbroken falls of the last {N['SESSIONS']} sessions on {D.expiry}; today's are added as they "
                      "form" + (f" (earlier falls missing: {self.why})" if self.why else ""))

    def _save(self, D):
        """31 Dec: what a restart must not forget: the falls known and used up, today's running falls, the last closes.
        The day's rows from before a restart are gone, so they cannot be worked out again. Text, so that the thread
        that writes the books never meets a half-changed list."""
        if getattr(self, "ctl", None) is None:
            return
        name = lambda key: f"{key[0]}|{key[1]}"
        self.ctl["md"] = json.dumps({"day": D.day, "expiry": str(D.expiry), "done": self.done,
                                     "lv": {name(k): v for k, v in self.lv.items() if v},
                                     "legs": {name(k): [g.top, g.vsum, g.n, g.low, g.lv] for k, g in self.legs.items()},
                                     "prev": {name(k): v for k, v in self.prev.items()}})

    def _restore(self, D):
        try:
            d = json.loads((getattr(self, "ctl", None) or {}).get("md") or "null")
            if not d or d["day"] != D.day or d["expiry"] != str(D.expiry):
                return
            key = lambda s: (int(s.split("|")[0]), s.split("|")[1])
            lv = {key(k): list(v) for k, v in d["lv"].items()}
            legs = {}
            for k, (top, vsum, n, low, own) in d["legs"].items():
                g = legs[key(k)] = Leg()
                g.top, g.vsum, g.n, g.low = top, vsum, n, low
                # a running fall and its entry in the list are one object: it deepens in place
                g.lv = next((x for x in lv.get(key(k), ()) if x == own), own)
            self.lv, self.legs, self.prev, self.done = lv, legs, {key(k): v for k, v in d["prev"].items()}, int(d["done"])
        except (ValueError, KeyError, TypeError, IndexError, AttributeError) as e:
            enginelog.say(f"mem_day: the saved state of today could not be read ({type(e).__name__}); it starts from the nightly falls")

    def _note(self, i, side, strike, note):
        self.log.append((int(i), side, strike, note))
        hm = 9 * 3600 + 15 * 60 + int(i)
        enginelog.say(f"mem_day {hm // 3600:02d}:{hm % 3600 // 60:02d}:{hm % 60:02d}: {note}")

    def _floor(self, e, g, dte0):
        f = trail(g)
        return (None, None) if f is None else (e * (1.0 + f), f"TRAIL {100 * f:+.0f} %")

    def _minute(self, m, D):
        """Take in closed minute m; [(strike, rr, last, volume multiple, level)] of the contracts that signal on it."""
        a, b = 60 * m, 60 * m + 59
        out = []
        if not np.isfinite(D.ltp[a:b + 1]).any():
            return out                                     # a minute from before a restart: nothing was kept of it
        for (k, rr), j in list(D.col.items()):
            px = D.ltp[a:b + 1, j]
            ok = px == px
            if not ok.any():
                continue
            px = px[ok]
            hi, lo, cl = float(px.max()), float(px.min()), float(px[-1])
            q1 = float(D.ttq[b, j])
            q0 = float(D.ttq[a - 1, j]) if a else 0.0
            mv = q1 - q0 if q1 == q1 and q0 == q0 and q1 > q0 else 0.0
            key = (k, rr)
            was, L = self.prev.get(key), self.lv.get(key)
            if L:
                hit = [x for x in L if cl >= N["OVER"] * x["H"] and (was is None or was < N["OVER"] * x["H"]) and mv >= N["VOL_X"] * x["vf"]]
                if hit:
                    x = max(hit, key=lambda r: r["H"])
                    out.append((k, rr, cl, mv / x["vf"], x))
                    self.lv[key] = [y for y in L if y not in hit]
            leg = self.legs.get(key)
            if leg is None:
                leg = self.legs[key] = Leg()
            new = leg.add(hi, lo, mv)
            if new is not None:
                self.lv.setdefault(key, []).append(new)
            self.prev[key] = cl
        return out

    def on_second(self, i, D, pos):
        if getattr(self, "_day", None) != D.day:
            self._reset(D)
        t, m = [], (i + 1) // 60 - 1                       # m: the minute that has just closed
        if m > self.done:
            for x in range(self.done + 1, m + 1):          # minutes missed are read if their rows exist, never traded
                t = self._minute(x, D)
            self.done = m
            self._save(D)
            if (i + 1) % 60 > N["LATE_S"]:
                t = []                                     # too late to be this minute's close
        if pos is not None:
            self.asked = None
            e, bid = float(pos["entry"]), float(D.bid[i, pos["j"]])
            if bid == bid and bid > 0:
                if bid <= e * (1.0 - N["SL"]):
                    return ("SELL", f"MEMORY DAY stop: bid {bid:.2f} is 10 % under {e:.2f}")
                g = float(pos.get("peak_bid") or 0.0) / e - 1.0
                f = trail(g)
                if f is not None and bid <= e * (1.0 + f) + 1e-9:
                    return ("SELL", f"MEMORY DAY trail: best {100 * g:+.1f} %, bid {bid:.2f} is {100 * N['TRAIL_GIVE']:.0f} points under it")
            if t:
                self._note(i, None, None, f"{len(t)} contracts signalled while a trade was held; nothing added")
            return None
        if self.asked is not None and i - self.asked > 10:
            self._note(i, None, None, "the signal was not filled (stale quote, delta under 0.50, a blackout or no print in time)")
            self.asked = None
        if not t:
            return None
        if D.hm[i] >= (N["LAST_EXPIRY"] if D.dte0 else N["LAST"]):
            self._note(i, None, None, "a signal inside the last minutes before the forced sale; nothing bought")
            return None
        nc = sum(1 for x in t if x[1] == "CE")
        np_ = len(t) - nc
        if nc == np_:
            self._note(i, None, None, f"tie: {nc} calls and {np_} puts over their tops; nothing bought")
            return None
        side = "CE" if nc > np_ else "PE"
        best = None
        for (k, rr), j in D.col.items():                   # the contract nearest the money of that side
            d, px = abs(float(D.delta[i, j])), float(D.ltp[i, j])
            if rr == side and d >= N["MIN_DELTA"] and px >= N["MIN_PX"] and (best is None or d < best[1]):
                best = (k, d, px)
        k0, _, px0, x0, L = max((x for x in t if x[1] == side), key=lambda r: r[3])
        said = (f"{k0} {side} at {px0:.2f}, over {100 * N['OVER'] - 100:.0f} % above its fall top {L['H']:.2f} (fell {100 * L['fall']:.0f} %, {L['from']}), "
                f"volume {x0:.1f}x, {max(nc, np_)} contracts with it")
        if best is None:
            self._note(i, side, None, f"signal {said}; no {side} with delta 0.50 or more to buy")
            return None
        self.asked = int(i)
        self._note(i, side, int(best[0]), f"signal {said}; buying {best[0]} {side}")
        return ("BUY", int(best[0]), side, f"MEMORY DAY {side}: {said}")
