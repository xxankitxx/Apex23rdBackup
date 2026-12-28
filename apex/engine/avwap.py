"""5 Dec 2026 (owner: "apply AVWAP concepts from a considerable high and a considerable low"; "Yes, build both").

AVWAP = the volume-weighted average price of the Nifty future since an anchor bar, on one-minute bars. Two anchors:
the bar of the HIGHEST high and the bar of the LOWEST low of the last five sessions and today so far. Only bars
BEFORE the current minute are read; the price is the last finished minute's close. This is the reading the study
used (research/tapes3dec/avwap.py, avwap_real.py) and nothing else is added here.

For a trade's side the SUPPORTIVE average is the one from the low for a call and the one from the high for a put.
gap = how far the price is beyond it on the trade's side, in points:
    near    0 to BAND points beyond       (two years of real option prices: the only band that made money)
    far     more than BAND beyond          (two years: lost in both halves; the recorded days say the opposite)
    wrong   on the wrong side of it

Two users:
  the trade card (apex/engine/voice.py)             the two levels, the held trade's gap, both counted records
  the shadow account conductor_av (conductor.py)    the live account, but the leader's trigger is taken only when
                                                    its gap is "near". A shadow: it never touches the real account.

Files:  <LEARN_DIR>/avwap_bars.json   one-minute bars of every recorded session (research/conductor/avwap.py, nightly)
        <LEARN_DIR>/avwap.json        the two counted records (same tool)
        <PAPER_DIR>/avwap_<day>.jsonl today's finished minutes, written by the engine so a restart keeps the day"""
from datetime import datetime
from functools import lru_cache
import glob
import json
import math
import os
import time

import numpy as np

from .. import config

LOOK = 5                    # sessions before today
BAND = 40.0                 # points
from ..config import FO_BAR_CAPACITY as NBAR
STALE_DAYS = 5              # the newest earlier session may be this many calendar days back (a long weekend is 4)
BARS_PATH = os.path.join(config.LEARN_DIR, "avwap_bars.json")
REC_PATH = os.path.join(config.LEARN_DIR, "avwap.json")
BAND_NAMES = {"near": f"within {BAND:.0f} points beside it", "far": f"more than {BAND:.0f} points beyond it", "wrong": "on the wrong side of it"}


def t_open_of(day):
    from datetime import datetime
    y, m, d = (int(x) for x in str(day).split("-"))
    return datetime(y, m, d, 9, 15, tzinfo=config.IST).timestamp()


def _arr(x, n=NBAR):
    a = np.full(n, np.nan)
    v = np.array([np.nan if y is None else float(y) for y in (x or [])][:n], dtype=float)
    a[:len(v)] = v
    return a


@lru_cache(maxsize=128)
def _contract(day):
    return config.monthly_expiry(datetime.fromisoformat(str(day)).replace(hour=10, tzinfo=config.IST))


def levels(prior, today, b):
    """prior: [(day, h, l, c, v)] oldest first (at most LOOK are read); today: (day, h, l, c, v); bars [0, b) of
    today only. -> {"px", "hi", "lo", "hi_at": (day, minute), "lo_at", "n_prior"} or None."""
    b = int(min(b, len(today[1])))
    if b < 2:
        return None
    expiry = _contract(today[0])
    S = [s for s in list(prior)[-LOOK:] if _contract(s[0]) == expiry] + [today]
    hs, ls, cs, vs = [], [], [], []
    for s in S:
        n = b if s is today else len(s[1])
        h, l, c, v = (np.asarray(x, dtype=float)[:n] for x in s[1:5])
        hs.append(h); ls.append(l); cs.append(c); vs.append(v)
    px = float(cs[-1][b - 1])
    if not math.isfinite(px):
        return None
    h, l, c, v = (np.concatenate(x) for x in (hs, ls, cs, vs))
    p = (h + l + c) / 3.0
    valid = np.isfinite(p)
    v[~(np.isfinite(v) & (v > 0) & valid)] = 0.0
    p[~valid] = 0.0  # Invalid prices have zero weight. Keep full slices for identical sum order.
    hh, ll = np.where(np.isfinite(h), h, -np.inf), np.where(np.isfinite(l), l, np.inf)
    ah, al = int(np.argmax(hh)), int(np.argmin(ll))
    if not math.isfinite(hh[ah]) or not math.isfinite(ll[al]):
        return None

    def mark(i):
        # Resolve only the two winning indices, preserving gaps and first ties.
        for session, highs in zip(S, hs):
            if i < len(highs):
                return session[0], i
            i -= len(highs)

    def av(a):
        w = v[a:].sum()
        return float((p[a:] * v[a:]).sum() / w) if w > 0 else None
    return {"px": px, "hi": av(ah), "lo": av(al), "hi_at": mark(ah), "lo_at": mark(al), "hi_px": float(hh[ah]), "lo_px": float(ll[al]),
            "n_prior": len(S) - 1, "last_prior": S[-2][0] if len(S) > 1 else None}


def gap(lv, side):
    """points the price is beyond the supportive average on the trade's side; None without a reading."""
    if not lv:
        return None
    ref = lv.get("lo") if side == "CE" else lv.get("hi")
    if ref is None:
        return None
    return (lv["px"] - ref) * (1.0 if side == "CE" else -1.0)


def band(g):
    return None if g is None else "wrong" if g < 0 else "near" if g <= BAND else "far"


def stale(lv, day):
    """True when the earlier sessions are missing or too old for the reading to be the five-day one."""
    from datetime import date
    if not lv or not lv.get("last_prior") or lv.get("n_prior", 0) < LOOK:
        return True
    try:
        return (date.fromisoformat(str(day)) - date.fromisoformat(lv["last_prior"])).days > STALE_DAYS
    except ValueError:
        return True


def refusal(lv, side, day=None):
    """The shadow account's rule on a leader trigger: None takes it, a text refuses it."""
    if lv is None:
        return "avwap: no five-day reading yet"
    if day is not None and stale(lv, day):
        return "avwap: earlier sessions' bars missing or old"
    g = gap(lv, side)
    k = band(g)
    if k is None:
        return "avwap: no five-day reading yet"
    if k == "near":
        return None
    name = "low" if side == "CE" else "high"
    if k == "wrong":
        return f"avwap: {side} {abs(g):.0f} points on the wrong side of the average from the five-day {name}"
    return f"avwap: {side} {g:.0f} points beyond the average from the five-day {name} (limit {BAND:.0f})"


_bars = {"mt": None, "days": {}}


def load_bars(path=None):
    """{day: (day, h, l, c, v)} from the nightly file; cached on the file's time. Never raises."""
    path = path or BARS_PATH
    try:
        mt = os.path.getmtime(path)
        if _bars["mt"] != (path, mt):
            with open(path, "r", encoding="utf-8") as f:
                raw = json.load(f).get("days") or {}
            _bars["days"] = {d: (d, _arr(x.get("h")), _arr(x.get("l")), _arr(x.get("c")), np.nan_to_num(_arr(x.get("v")))) for d, x in raw.items()}
            _bars["mt"] = (path, mt)
        return _bars["days"]
    except (OSError, ValueError, AttributeError, TypeError):
        return {}


def _read_day_file(path):
    h, l, c, v = (np.full(NBAR, np.nan) for _ in range(4))
    v[:] = 0.0
    cv = None
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                try:
                    r = json.loads(line)
                    b = int(r["b"])
                    if 0 <= b < NBAR:
                        h[b], l[b], c[b], v[b] = (float("nan") if r.get(k) is None else float(r[k]) for k in ("h", "l", "c", "v"))
                        v[b] = 0.0 if not math.isfinite(v[b]) else v[b]
                        cv = r.get("cv", cv)
                except (ValueError, KeyError, TypeError):
                    continue
    except OSError:
        return None
    return h, l, c, v, cv


def load_prior(day, bars_path=None, paper_dir=None):
    """The sessions before `day`, oldest first, last LOOK: the nightly file, and for a session it does not hold yet
    the engine's own minute file of that day."""
    S = {d: s for d, s in load_bars(bars_path).items() if d < str(day)}
    for p in glob.glob(os.path.join(paper_dir or config.PAPER_DIR, "avwap_*.jsonl")):
        d = os.path.basename(p)[len("avwap_"):-len(".jsonl")]
        if d < str(day) and d not in S:
            r = _read_day_file(p)
            if r is not None and np.isfinite(r[2]).sum() >= 60:
                S[d] = (d,) + r[:4]
    return [S[d] for d in sorted(S)][-LOOK:]


def offline(day, t, bars_path=None):
    """The reading at second t of a recorded session, from the nightly bars alone (apex/conductor/account_sim)."""
    S = load_bars(bars_path)
    today = S.get(str(day))
    if today is None:
        return None
    return levels([S[d] for d in sorted(S) if d < str(day)], today, int((float(t) - t_open_of(day)) // 60))


class Live:
    """Today's one-minute bars of the future from the engine's 1 Hz feed, and the reading at any second."""

    def __init__(self, day, t_open=None, prior=None, path=None, persist=True):
        self.keep_open = False
        self._journal = None
        self.journal_errors = 0
        self.day = str(day)
        self.t_open = float(t_open if t_open is not None else t_open_of(day))
        self.prior = list(prior) if prior is not None else load_prior(day)
        self.path = path if path is not None else (os.path.join(config.PAPER_DIR, f"avwap_{self.day}.jsonl") if persist else None)
        self.h, self.l, self.c = (np.full(NBAR, np.nan) for _ in range(3))
        self.v = np.zeros(NBAR)
        self._b = None              # the minute being built
        self._base = None           # cumulative volume at the end of the last finished minute
        self._cv = None             # the latest cumulative volume
        self._memo = {}             # minute -> its reading (the bars before a minute never change once it has begun)
        if self.path and os.path.exists(self.path):
            r = _read_day_file(self.path)
            if r is not None:
                self.h, self.l, self.c, self.v = r[:4]
                self._base = self._cv = r[4]

    def _close(self):
        b = self._b
        if b is None:
            return
        if self._cv is not None and self._base is not None:
            self.v[b] = max(0.0, float(self._cv) - float(self._base))
        self._base = self._cv if self._cv is not None else self._base
        self._b = None
        if self.path:
            f3 = lambda x: None if not math.isfinite(x) else round(float(x), 2)
            try:
                line = json.dumps({"b": b, "h": f3(self.h[b]), "l": f3(self.l[b]), "c": f3(self.c[b]), "v": float(self.v[b]), "cv": self._base}) + "\n"
                if self.keep_open:
                    # On Windows opening and closing the same file on each
                    # rollover can block the trading thread. Keep a single
                    # append handle. Flush every bar before returning as before.
                    f = self._journal
                    if f is None or f.closed or f.name != self.path:
                        self.close_journal()
                        f = self._journal = open(self.path, "a", encoding="utf-8")
                    f.write(line)
                    f.flush()
                else:
                    with open(self.path, "a", encoding="utf-8") as f:
                        f.write(line)
            except OSError:
                self.close_journal()
                self.journal_errors += 1

    def close_journal(self):
        """Release only the append handle. Never close the unfinished price bar."""
        f, self._journal = self._journal, None
        if f is not None:
            try:
                f.close()
            except OSError:
                self.journal_errors += 1

    def update(self, now_s, px, cv=None):
        """one second: the future's price and its cumulative volume for the day."""
        b = int((float(now_s) - self.t_open) // 60)
        if not (0 <= b < NBAR) or px is None or not math.isfinite(px) or px <= 0:
            return
        if self._b is not None and b != self._b:
            self._close()
        if cv is not None and math.isfinite(cv) and cv > 0:
            if self._base is None:
                self._base = float(cv)
            self._cv = float(cv)
        if self._b is None:                               # the minute opens: whatever a restart loaded is replaced
            self._b = b
            self.h[b] = self.l[b] = self.c[b] = px
            self.v[b] = 0.0
            return
        if px > self.h[b]:
            self.h[b] = px
        if px < self.l[b]:
            self.l[b] = px
        self.c[b] = px

    def read(self, now_s):
        """levels() for the minute of now_s (bars before it only); one computation a minute."""
        b = int((float(now_s) - self.t_open) // 60)
        if self._b is not None and b > self._b:
            self._close()
        b = max(0, min(b, NBAR))
        if b not in self._memo:
            self._memo[b] = levels(self.prior, (self.day, self.h, self.l, self.c, self.v), b)
        return self._memo[b]


_rec = {"mt": None, "rec": None}


def load_record(path=None):
    path = path or REC_PATH
    try:
        mt = os.path.getmtime(path)
        if _rec["mt"] != (path, mt):
            with open(path, "r", encoding="utf-8") as f:
                _rec["rec"] = json.load(f)
            _rec["mt"] = (path, mt)
        return _rec["rec"]
    except (OSError, ValueError):
        return None


def record(k, rec=None):
    """The counted record of band k in both sets: [{"set", "label", "n", "lost_pct", "per_trade", "days", "from",
    "to"}], a set with fewer than 20 trades in the band is still shown with its count (the card says how few)."""
    rec = rec if rec is not None else load_record()
    out = []
    for key in ("real", "tape"):
        s = (rec or {}).get(key) or {}
        c = (s.get("bands") or {}).get(k)
        if not c or not c.get("n"):
            continue
        out.append({"set": key, "label": s.get("label") or key, "n": int(c["n"]), "lost_pct": round(100.0 * c["lost"] / c["n"]),
                    "per_trade": round(float(c["sum"]) / c["n"], 1), "days": s.get("n_days"), "from": s.get("from"), "to": s.get("to")})
    return out


@lru_cache(maxsize=128)
def _anchor_day(day):
    if len(day) == 10 and day[4] == day[7] == "-":
        return datetime.fromisoformat(day).timetuple()
    return time.strptime(day, '%Y-%m-%d')


def card(live, now_s, side=None, t_in=None):
    """What the trade card shows. side/t_in of the held trade, if any: its gap is read at the entry's minute."""
    lv = live.read(now_s)
    if lv is None:
        return None
    lab = lambda at: f"{time.strftime('%d %b', _anchor_day(at[0])).lstrip('0')} {(555 + at[1]) // 60:02d}:{(555 + at[1]) % 60:02d}"
    out = {"px": round(lv["px"], 1), "hi": None if lv["hi"] is None else round(lv["hi"], 1), "lo": None if lv["lo"] is None else round(lv["lo"], 1),
           "hi_at": lab(lv["hi_at"]), "lo_at": lab(lv["lo_at"]), "hi_px": round(lv["hi_px"], 1), "lo_px": round(lv["lo_px"], 1),
           "n_prior": lv["n_prior"], "stale": stale(lv, live.day), "band_pts": BAND}
    if side in ("CE", "PE"):
        le = live.read(t_in) if t_in else lv
        g0, g1 = gap(le, side), gap(lv, side)
        k = band(g0)
        out.update(side=side, anchor="low" if side == "CE" else "high", gap_in=None if g0 is None else round(g0, 1),
                   gap_now=None if g1 is None else round(g1, 1), band=k, band_text=BAND_NAMES.get(k), record=record(k) if k else [])
    return out
