"""PIN risk levels for the live panel, worked out here from this system's own feed (31 Dec 2026, owner: "tomorrow onwards, I
do not want to be dependent on Vajra. My friends who run this same code does not have that"). DISPLAY ONLY: run by the
gateway for the page; no book and no account reads it. Nothing extra is subscribed to.

The recipe is the owner's own, from the Vajra project (engine/trigger_engine.py, freshness_engine.py and its settings):
  basis  the forward less Nifty. The forward is the traded future when it expires with the options (the week of the monthly
         expiry), else the at-the-money strike + call - put.
  upper  one strike below the money: strike + the call's average traded price today + 10 %, to the nearest 5, less basis.
  lower  one strike above the money: strike - the put's average traded price today + 10 %, to the nearest 5, less basis.
  On every day but the expiry day a level is pulled nearer when the option would already trade 20 % over its average price
  sooner than that, never nearer than 25 points and never further than the plain level.
Set at 09:20, then every 20 minutes, and held in between so that Nifty can move against them. Vajra also sets them again
after each of its OWN paper trades and pauses; those trades do not exist here, so between two settings the two can differ.

near   the level Nifty is nearer to: "upper" speaks for a CALL, "lower" for a PUT, None exactly in the middle. Beyond a
       level counts as nearest to it.
Counted on 49 recorded days (Vajra's levels): the live account lost 77 of 136 trades with this support and 39 of 68
against it, 57 % both."""
import json
import math
import os
import threading
import time
from collections import deque
from statistics import median

from . import config

STEP = 50
PAD, ROUND = 0.10, 5
MTM_PAD, FLOOR, DELTA = 0.20, 25.0, 0.65        # not on the expiry day
FIRST, EVERY = 9 * 3600 + 20 * 60, 1200         # 09:20, then every 20 minutes
INDEX_STOPS = 15 * 3600 + 30 * 60               # from here Nifty itself stands still: forward less the last basis
RETRY_S = 30.0
MAX_BASIS = 150.0                               # a larger gap between Nifty and its forward is a bad price
SPOT_S, LEG_S = 10.0, 60.0                      # oldest price allowed: Nifty, an option or the future
KEEP_S = 0.5                                    # one reading serves every open page


def _r(x, step=ROUND):
    return float(math.floor(x / step + 0.5 + 1e-9) * step)          # halves go up


def _ok(x):
    return isinstance(x, (int, float)) and math.isfinite(x) and x > 0


def forward(spot, q, fut):
    """(at-the-money strike, forward) or None. q(strike, right) gives (last price, average price) or None."""
    atm = int(_r(spot, STEP))
    if fut is not None:
        return (atm, fut) if _ok(fut) else None
    c, p = q(atm, "call"), q(atm, "put")
    return (atm, atm + c[0] - p[0]) if c and p and _ok(c[0]) and _ok(p[0]) else None


def _slope(q, k, right):
    a, b = q(k - STEP, right), q(k + STEP, right)
    if not a or not b or not _ok(a[0]) or not _ok(b[0]):
        return DELTA
    return min(0.98, max(0.30, abs(a[0] - b[0]) / (2.0 * STEP)))


def levels(spot, atm, basis, q, expiry_day):
    """(lower, upper), or None when a price is missing."""
    kc, kp = atm - STEP, atm + STEP
    c, p = q(kc, "call"), q(kp, "put")
    if not c or not p or not _ok(c[1]) or not _ok(p[1]):
        return None
    up0, lo0 = kc + _r(c[1] * (1 + PAD)) - basis, kp - _r(p[1] * (1 + PAD)) - basis
    if expiry_day:
        return (lo0, up0) if up0 > lo0 else None
    if not _ok(c[0]) or not _ok(p[0]):
        return None
    up = min(up0 - spot, max(((1 + MTM_PAD) * c[1] - c[0]) / _slope(q, kc, "call"), FLOOR))
    dn = min(spot - lo0, max(((1 + MTM_PAD) * p[1] - p[0]) / _slope(q, kp, "put"), FLOOR))
    hi = min(max(_r(spot + up), math.ceil((spot + FLOOR) / ROUND) * ROUND), up0)
    lo = max(min(_r(spot - dn), math.floor((spot - FLOOR) / ROUND) * ROUND), lo0)
    if hi > lo:
        return lo, hi
    return (lo0, up0) if up0 > lo0 else None


class Pin:
    """The held levels of one day. step() is given the time and the prices; it keeps no clock of its own."""

    def __init__(self):
        self.day = None
        self._new(None)

    def _new(self, day):
        self.day, self.set, self.slot, self.tried = day, None, None, -1e9
        self.gaps, self._gap_at, self.ref = deque(maxlen=300), -1e9, None

    def restore(self, day, row):
        """A gateway restarted during the day goes on with the levels it had."""
        self._new(day)
        try:
            lo, up, slot = float(row["lower"]), float(row["upper"]), int(row["slot"])
            if row["day"] == day and 1000 < lo < up < 1e6 and slot >= 0:
                self.set, self.slot, self.ref = {"lower": lo, "upper": up, "set_at": float(row["set_at"])}, slot, float(row["basis"])
        except (KeyError, TypeError, ValueError):
            pass

    def step(self, now, spot, q, fut, expiry_day):
        """(answer, new) where new is the record of a setting made now, else None."""
        t = time.gmtime(now + 19800)
        day, sec = time.strftime("%Y-%m-%d", t), t.tm_hour * 3600 + t.tm_min * 60 + t.tm_sec
        if day != self.day:
            self._new(day)
        if sec < FIRST:
            return {"ok": False, "why": "The levels are set at 09:20"}, None
        f = forward(spot, q, fut) if _ok(spot) else None
        if sec >= INDEX_STOPS:                                  # the auction's index price is not what options trade at
            ref = median(self.gaps) if self.gaps else self.ref
            fw = f and f[1]
            spot = fw - ref if fw and ref is not None else None
            f = forward(spot, q, fut) if _ok(spot) else None
        if not _ok(spot):
            return {"ok": False, "why": "Waiting for the Nifty price"}, None
        basis = f[1] - spot if f and abs(f[1] - spot) <= MAX_BASIS else None
        if basis is not None and sec < INDEX_STOPS and (not self.gaps or now - self._gap_at >= 1.0):
            self.gaps.append(basis)
            self._gap_at = now
        slot, new = (sec - FIRST) // EVERY, None
        if slot != self.slot and now - self.tried >= RETRY_S:
            self.tried = now
            v = levels(spot, f[0], basis, q, expiry_day) if basis is not None else None
            if v:
                self.set, self.slot, self.ref, self.tried = {"lower": v[0], "upper": v[1], "set_at": now}, slot, basis, -1e9
                new = {"day": day, "slot": slot, "set_at": round(now, 1), "lower": round(v[0], 2), "upper": round(v[1], 2),
                       "spot": round(spot, 2), "atm": f[0], "basis": round(basis, 2), "expiry_day": bool(expiry_day)}
        if not self.set:
            return {"ok": False, "why": "Waiting for option prices to set the levels"}, None
        lo, up = self.set["lower"], self.set["upper"]
        du, dl = up - spot, spot - lo
        return {"ok": True, "at": now, "spot": round(spot, 2), "upper": round(up, 2), "lower": round(lo, 2),
                "to_upper": round(du, 2), "to_lower": round(dl, 2),
                "near": None if abs(du - dl) < 0.005 else "upper" if du < dl else "lower",
                "held": slot != self.slot, "set_at": self.set["set_at"], "source": "own"}, new


class Reader:
    """Takes the prices from the feed's shared table and keeps the day's settings in data/learning/pinrisk_<day>.jsonl."""

    def __init__(self, table):
        self.t, self.pin, self.ver = table, Pin(), None
        self.spot = self.fut = self.exp = self.fut_exp = None
        self.legs = {}

    def _registry(self):
        v = int(self.t.c("reg_version"))
        if v == self.ver:
            return
        with open(config.INSTRUMENTS_JSON, encoding="utf-8") as f:
            reg = json.load(f)
        if int(reg.get("version", -1)) != v:                    # the file and the table are of different moments: next time
            raise ValueError("registry is changing")
        own = [i for i in reg["items"] if i.get("sym") == "NIFTY"]
        one = lambda kind: next((i for i in own if i["kind"] == kind), {})
        self.spot, self.fut, self.fut_exp = one("spot").get("id"), one("fut").get("id"), one("fut").get("expiry")
        opts = [i for i in own if i["kind"] == "opt"]
        self.exp = min((i["expiry"] for i in opts), default=None)
        self.legs = {(int(i["strike"]), i["right"]): i["id"] for i in opts if i["expiry"] == self.exp}
        self.ver = v

    def _row(self, i, now, oldest):
        """(last price, average price) of one row, or None when it is old, from another day, or being written."""
        if i is None:
            return None
        r = self.t.rows
        for _ in range(5):
            s = int(r["seq"][i])
            px, avg, at, ltt = float(r["ltp"][i]), float(r["avg"][i]), int(r["recv_ns"][i]) / 1e9, float(r["ltt"][i])
            if not s & 1 and int(r["seq"][i]) == s:
                today = _ok(ltt) and int((ltt + 19800) // 86400) == int((now + 19800) // 86400)
                return (px, avg) if today and now - at <= oldest else None
        return None

    def _file(self, day):
        return os.path.join(config.LEARN_DIR, f"pinrisk_{day}.jsonl")

    def _restore(self, day):
        row = {}
        try:
            with open(self._file(day), encoding="utf-8") as f:
                for line in f:
                    try:
                        row = json.loads(line)
                    except ValueError:
                        continue
        except OSError:
            pass
        self.pin.restore(day, row if isinstance(row, dict) else {})

    def read(self):
        self._registry()
        now = self.t.now_ns() / 1e9
        live = int(self.t.c("feed_state")) in (1, 2, 3)         # practice sessions and replays leave no record
        day = time.strftime("%Y-%m-%d", time.gmtime(now + 19800))
        if day != self.pin.day and live:
            self._restore(day)
        q = lambda k, right: self._row(self.legs.get((int(k), right)), now, LEG_S)
        s = self._row(self.spot, now, SPOT_S if (now + 19800) % 86400 < INDEX_STOPS else 1e9)
        fut = None
        if self.fut_exp and self.fut_exp == self.exp:
            fut = (self._row(self.fut, now, LEG_S) or (math.nan, 0))[0]
        out, new = self.pin.step(now, s and s[0], q, fut, self.exp == day)
        if new and live:
            try:
                with open(self._file(day), "a", encoding="utf-8") as f:
                    f.write(json.dumps(new) + "\n")
            except OSError:                                      # a restart would set them afresh; the page is not held up
                pass
        return out


_lock = threading.Lock()
_kept = {"t": -1e9, "v": None}
_reader = None


def read(table):
    global _reader
    if _reader is None or _reader.t is not table:
        _reader = Reader(table)
    return _reader.read()


def current(table):
    with _lock:
        if time.monotonic() - _kept["t"] >= KEEP_S:
            try:
                _kept["v"] = read(table)
            except Exception:                                    # a display reading must never fail the gateway
                _kept["v"] = {"ok": False, "why": "The PIN risk levels cannot be worked out just now"}
            _kept["t"] = time.monotonic()
        return _kept["v"]


def keep(table):
    """Look once a second, so that the levels are set on time even when no page is open."""
    def run():
        while True:
            current(table)
            time.sleep(1.0)
    threading.Thread(target=run, name="pinrisk", daemon=True).start()
