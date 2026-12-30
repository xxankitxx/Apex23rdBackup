"""Side watch (16 Dec 2026, owner: "I want this to be displayed somewhere in my UI so that I have an idea to stay away
from certain kinds of trades"): the owner's second setup, as a reading on the screen. DISPLAY ONLY: no book and no
account reads it.

The owner's reading of an option chart: draw the anchored VWAP from the PREVIOUS session's first candle. While the
in-the-money PUT trades above that line its sellers are losing (bearish); while the in-the-money CALL trades under its
line its sellers are winning (bearish too). "I will not turn bullish until" a candle has formed wholly under the put's
line. The mirror holds for puts.

Here, once a minute:
  line      = (yesterday's average traded price x yesterday's quantity + today's average traded price x today's quantity)
              / (the two quantities). Both averages are the exchange's own figures; yesterday's come from
              data/learning/fall_levels.json (research/conductor/fall_levels.py, each night).
  candle    15-minute candles of the last traded price. A candle wholly above the line sets the contract ABOVE, one
              wholly below sets it BELOW; a candle that touches the line changes nothing. The state at yesterday's
              close is carried in.
  the two   the put about 100 points in the money and the call about 100 points in the money, by the forward now;
              when yesterday's figures do not hold that strike, the nearest strike of that side they do hold.
  CALLS     STAY AWAY when the put is ABOVE its line or the call is BELOW its line; CLEAR when the put is BELOW and the
              call is ABOVE; otherwise UNSETTLED. PUTS: the mirror.

30 Dec (owner: "develop the side watch panel in a more thorough manner"): the view also carries, for the two contracts,
the day's 15-minute candles with the line at each close, the candle now forming, how many of the watched strikes stand
above and below their lines, and each change of the verdict with its time. The verdict itself is unchanged.

Evidence, said on the panel too (research/setups16dec/avwap_acc.py, 38 recorded days): this reading did NOT separate
winning trades from losing ones: the account's refused trades lost 25 of 85, the allowed ones 26 of 101, and the
refused ones made more a trade. It is the owner's chart discipline put on the screen, not a tested filter."""
import json
import os

import numpy as np

from .. import config

PATH = os.path.join(config.LEARN_DIR, "fall_levels.json")
N = dict(CANDLE_S=900, ITM=100.0, STEP=50.0, WATCHED=0.9)
WORD = {1: "above", 0: "below", -1: "unsettled"}


def load_prev(day, expiry, path=None):
    """({(strike, rr): (avg, qty, state)}, asof, why) for session `day` of weekly `expiry`. The figures must come from
    the trading day immediately before `day` (council.mem_brk.block_for), or there is no reading."""
    from .council import mem_brk
    b, why = mem_brk.block_for(day, expiry, PATH if path is None else path)
    if b is None:
        return {}, None, why
    out = {}
    for key, v in (b.get("avwap") or {}).items():
        try:
            k, rr = key.split("|")
            a, q, st = float(v[0]), float(v[1]), int(v[2])
        except (ValueError, TypeError, IndexError, KeyError):
            continue
        if rr in ("CE", "PE") and a > 0 and q > 0 and st in (1, 0, -1):
            out[(int(float(k)), rr)] = (a, q, st)
    return out, b.get("asof"), (None if out else "the nightly file has no AVWAP figures for this week")


def _dmon(iso):
    try:
        y, m, d = (int(x) for x in str(iso).split("-"))
        return f"{d} {config._MONTHS[m]}"
    except (ValueError, IndexError):
        return "the session before"


def verdict(opp, own):
    """What to do with ONE side given the other side's in-the-money option (opp) and its own (own): states 1/0/-1."""
    if opp == 1 or own == 0:
        return "away"
    if opp == 0 and own == 1:
        return "clear"
    return "unsettled"


class Live:
    def __init__(self, day, expiry, path=None):
        self.day, self.expiry = day, expiry
        self.prev, self.asof, self.why = load_prev(day, expiry, path)
        self.st = {k: v[2] for k, v in self.prev.items()}      # the state of each contract, carried in from yesterday
        self.since = {}                                        # contract -> candle index today that last set its state
        self.done = -1                                         # the last 15-minute candle judged
        self.missed = 0                                        # candles the engine did not watch whole (a restart)
        self.bars = {}                                         # contract -> today's judged candles [n, open, high, low, close, line]
        self.turns = []                                        # [time, calls, puts] each time the verdict changed today
        self.v, self.err = None, None

    def saved(self):
        """What a restart needs: every contract's state and the candle that set it (kept in the screen's own file)."""
        return {"done": int(self.done), "missed": int(self.missed), "turns": self.turns,
                "bars": {f"{k}|{rr}": b for (k, rr), b in self.bars.items()},
                "st": {f"{k}|{rr}": [int(self.st.get((k, rr), -1)), self.since.get((k, rr))] for (k, rr) in self.prev}}

    def restore(self, view):
        """17 Dec: take today's states back from the last file this engine wrote. A restarted engine has no rows from
        before the restart, so without this every contract fell back to YESTERDAY's state and the screen said so
        until a new whole candle formed. True when the file was today's and was used."""
        try:
            if not isinstance(view, dict) or view.get("day") != self.day or view.get("expiry") != self.expiry:
                return False
            sv = view.get("state") or {}
            done, st = int(sv["done"]), sv["st"]
            if not isinstance(st, dict) or done < -1 or done > 24:
                return False
            new_st, new_since = dict(self.st), {}
            for key, (state, since) in st.items():
                k, rr = key.split("|")
                kk = (int(k), rr)
                if kk in self.prev and int(state) in (1, 0, -1):
                    new_st[kk] = int(state)
                    if since is not None and 0 <= int(since) <= done:
                        new_since[kk] = int(since)
        except (KeyError, ValueError, TypeError, AttributeError):
            return False
        self.st, self.since, self.done, self.missed = new_st, new_since, done, int(sv.get("missed") or 0)
        try:                                                   # the drawing's history: worth keeping, never worth losing the states for
            bars = {}
            for key, rows in (sv.get("bars") or {}).items():
                k, rr = key.split("|")
                if (int(k), rr) in self.prev:
                    bars[(int(k), rr)] = [[int(r[0])] + [float(x) for x in r[1:6]] for r in rows if len(r) == 6 and 0 <= int(r[0]) <= done]
            self.turns = [[str(t), str(a), str(b)] for t, a, b in (sv.get("turns") or [])][-40:]
            self.bars = bars
        except (KeyError, ValueError, TypeError, AttributeError):
            self.bars, self.turns = {}, []
        return True

    def line(self, D, i, key):
        j = D.col.get(key)
        p = self.prev.get(key)
        if j is None or p is None:
            return None
        a, q = float(D.avg[i, j]), float(D.ttq[i, j])
        if not (a > 0 and q > 0):                              # nothing traded today yet: the line is yesterday's average
            return p[0]
        return (p[0] * p[1] + a * q) / (p[1] + q)

    def _candles(self, D, i):
        c = N["CANDLE_S"]
        last = (i + 1) // c - 1                                # the last candle that has closed by row i
        for b in range(self.done + 1, last + 1):
            e = b * c + c - 1
            seen = np.isfinite(D.fwd[b * c:e + 1]) | np.isfinite(D.spot[b * c:e + 1])
            if seen.mean() < N["WATCHED"]:                     # 17 Dec: the engine was down for part of this candle (its
                self.missed += 1                               # rows are empty): half a candle must not set a state
                continue
            # Reduce completed rows together, keeping the finite-data gate
            # separate. A column may contain only NaNs or infinities.
            prices = getattr(D, "ltp", None)
            batch = (len(self.prev) >= 8 and type(prices) is np.ndarray
                     and prices.ndim == 2 and prices.dtype.kind == "f" and len(prices) > e)
            if batch:
                block = prices[b * c:e + 1]
                valid = np.isfinite(block).any(axis=0)
                lows = np.fmin.reduce(block, axis=0)
                highs = np.fmax.reduce(block, axis=0)
            for key in self.prev:
                j = D.col.get(key)
                if j is None:
                    continue
                if batch:
                    ln = self.line(D, e, key)
                    if ln is None or not valid[j]:
                        continue
                    lo, hi = float(lows[j]), float(highs[j])
                else:
                    seg = D.ltp[b * c:e + 1, j]
                    ln = self.line(D, e, key)
                    if ln is None or not np.isfinite(seg).any():
                        continue
                    lo, hi = float(np.nanmin(seg)), float(np.nanmax(seg))
                self._bar(D, b * c, e, j, key, b, lo, hi, ln)
                s = 1 if lo > ln else 0 if hi < ln else None
                if s is not None:
                    if s != self.st.get(key):
                        self.since[key] = b
                    self.st[key] = s
        self.done = max(self.done, last)

    def _bar(self, D, a, e, j, key, b, lo, hi, ln):
        seg = D.ltp[a:e + 1, j]
        ok = seg[np.isfinite(seg)]
        if len(ok):
            self.bars.setdefault(key, []).append([int(b)] + [round(float(x), 2) for x in (ok[0], hi, lo, ok[-1], ln)])

    def _forming(self, D, i, key):
        """The candle not closed yet: [n, open, high, low, last, line now], or None."""
        c, j, ln = N["CANDLE_S"], D.col.get(key), self.line(D, i, key)
        a = (i + 1) // c * c
        if j is None or ln is None or a > i:
            return None
        ok = D.ltp[a:i + 1, j]
        ok = ok[np.isfinite(ok)]
        return [int(a // c)] + [round(float(x), 2) for x in (ok[0], ok.max(), ok.min(), ok[-1], ln)] if len(ok) else None

    def _story(self, D, i, c, p, t):
        """What the panel draws besides the verdict (30 Dec). Nothing here decides anything."""
        out = {}
        for o, name in ((c, "call"), (p, "put")):
            key = (o["strike"], o["side"])
            st = [s for (k, rr), s in self.st.items() if rr == o["side"] and (k, rr) in D.col]
            out[name] = {"bars": self.bars.get(key, []), "now": self._forming(D, i, key),
                         "above": st.count(1), "below": st.count(0), "of": len(st)}
        n = (i + 1) // N["CANDLE_S"] + 1
        m = 9 * 60 + 15 + 15 * n
        out["next"] = f"{m // 60:02d}:{m % 60:02d}" if n <= 25 else None
        now = [verdict(p["state"], c["state"]), verdict(c["state"], p["state"])]
        if not self.turns or self.turns[-1][1:] != now:
            self.turns = (self.turns + [[t] + now])[-40:]
        out["turns"] = self.turns
        return out

    def _one(self, D, i, key):
        j = D.col.get(key)
        ln = self.line(D, i, key)
        px = float(D.ltp[i, j]) if j is not None else float("nan")
        if ln is None or not px > 0:
            return {"strike": key[0], "side": key[1], "state": -1, "word": "no reading"}
        st = self.st.get(key, -1)
        b = self.since.get(key)
        m = None if b is None else 9 * 60 + 15 + 15 * (b + 1)
        return {"strike": key[0], "side": key[1], "px": round(px, 2), "line": round(ln, 2), "gap_pct": round(100.0 * (px / ln - 1.0), 1),
                "state": st, "word": WORD[st], "since": (_dmon(self.asof) if st != -1 else None) if m is None else f"{m // 60:02d}:{m % 60:02d}"}

    def _near(self, D, k, rr):
        """(k, rr) when yesterday's figures hold it; else the nearest strike of that side they do hold (on the day
        after expiry the feed recorded only the new week's at-the-money +- 4 strikes the day before)."""
        if (k, rr) in self.prev and (k, rr) in D.col:
            return (k, rr)
        ks = [kk for (kk, r) in self.prev if r == rr and (kk, r) in D.col]
        return (min(ks, key=lambda x: abs(x - k)), rr) if ks else (k, rr)

    def minute(self, D, i):
        """The view for the screen at row i (rows <= i only)."""
        hm = 9 * 60 + 15 + (i + 1) // 60
        base = {"day": self.day, "expiry": self.expiry, "t": f"{hm // 60:02d}:{hm % 60:02d}", "asof": self.asof}
        if not self.prev:
            self.v = dict(base, ok=False, why=self.why or "no figures from the session before")
            return self.v
        self._candles(D, i)
        F = float(D.fwd[i])
        if not F == F:
            self.v = dict(base, ok=False, why="no forward yet")
            return self.v
        kc = int(np.floor(F / N["STEP"]) * N["STEP"] - N["ITM"])
        kp = int(np.ceil(F / N["STEP"]) * N["STEP"] + N["ITM"])
        c, p = self._one(D, i, self._near(D, kc, "CE")), self._one(D, i, self._near(D, kp, "PE"))
        c["want"], p["want"] = kc, kp                         # the strike asked for; "strike" is the one read
        try:
            story = self._story(D, i, c, p, base["t"])
        except Exception:                                      # the drawing may be missing; the verdict may not
            story = None
        self.v = dict(base, ok=True, story=story, F=round(F, 1), call=c, put=p, missed=int(self.missed),
                      calls=verdict(p["state"], c["state"]), puts=verdict(c["state"], p["state"]), state=self.saved())
        # Isolated optional evidence for the dashboard. Keep the original verdict,
        # saved state and publication working even if a new input is absent.
        try:
            from .sidewatch_samples import evidence
            self.v["samples"] = evidence(self, D, i, c, p)
        except Exception:
            self.v["samples"] = None
        return self.v
