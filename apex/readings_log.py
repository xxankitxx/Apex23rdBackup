"""One line a minute with what the screen's readings said for BOTH sides, trade or no trade (23 Dec 2026, docs/187 G).

Why: nobody can yet say whether the readings behind the LIVE call pick winners, because they were only kept for trades
the live account took (research/live23dec/L/SCORES.md). With these lines any book's entry can be matched to the minute
before it. Written by the live gateway's recorder thread from the published state, never by the engine: nothing here
is read back by any rule.

File: data/paper/readings_DAY.jsonl. Raw readings are kept, not scores: weights and scales can change later. A reading
that is absent, stale or unreadable is null, never 0. The five market conditions are published only for a held trade,
so they are null while flat.
"""
import json
import math
import os
from pathlib import Path

from . import config

VERSION = 1
STALE_S = 200.0             # side files are rewritten at least once a minute while they work
SIDES = ("CE", "PE")


def _num(v):
    return v if type(v) in (int, float) and math.isfinite(v) else None


def _side_file(folder, name, suffix, day, now_s):
    """The payload when it is today's and fresh, else None."""
    try:
        path = Path(folder) / f"{name}{suffix}.json"
        age = now_s - path.stat().st_mtime
        if not -5 <= age <= STALE_S:
            return None
        d = json.loads(path.read_bytes())
        if not isinstance(d, dict) or d.get("ok") is not True or (d.get("day") or d.get("date") or day) != day:
            return None
        return d
    except (OSError, ValueError, RecursionError):
        return None


def line(s, folder, suffix, now_s):
    """The record for one published state, or None when it is not a state with a clock."""
    now = s.get("now")
    if not isinstance(now, str) or len(now) < 19:
        return None
    day = now[:10]
    voice = s.get("voice") if isinstance(s.get("voice"), dict) else {}
    sn = voice.get("now") if isinstance(voice.get("now"), dict) else {}
    fc = s.get("forecast") if isinstance(s.get("forecast"), dict) else {}
    pos = s.get("pos") if isinstance(s.get("pos"), dict) else None
    rows = {}
    if fc.get("ready"):
        for r in fc.get("rows") or []:
            if isinstance(r, dict) and r.get("side") in SIDES and r.get("tag") == "exe":
                rows.setdefault(r["side"], {k: _num(r.get(k)) for k in ("strike", "ask", "up", "down", "edge")})
    watch = _side_file(folder, "side_watch", suffix, day, now_s) or {}
    hold = _side_file(folder, "premium_hold", suffix, day, now_s)
    flags = None
    if hold is not None and isinstance(hold.get("events"), list):
        flags = {k: sum(1 for e in hold["events"] if isinstance(e, dict) and e.get("active") and e.get("side") == k)
                 for k in SIDES}
    lab = _side_file(folder, "forecast_lab", suffix, day, now_s) or {}
    plain = lab.get("plain") if isinstance(lab.get("plain"), dict) else {}
    lean = next((str(r.get("text"))[:120] for r in plain.get("rows") or []
                 if isinstance(r, dict) and r.get("k") == "way"), None)
    held = None
    if pos:
        cond = (voice.get("hold") or {}).get("cond") if isinstance(voice.get("hold"), dict) else None
        held = dict(key=pos.get("key"), side=pos.get("rr"), src=pos.get("src"), t_in=_num(pos.get("t_in")),
                    win_chance=pos.get("win_chance"),
                    conditions=[[r.get("key"), r.get("dir")] for r in (cond or {}).get("readings") or []
                                if isinstance(r, dict)] or None)
    return dict(v=VERSION, t=now[11:19], ts=_num(s.get("published_s")), mode=s.get("mode"),
                spot=_num(s.get("spot")), fut=_num(s.get("fut")), vix=_num(s.get("vix")), expiry=s.get("w0"),
                now=dict(score=_num(sn.get("score")), side=sn.get("side"),
                         readings=[[r.get("key"), r.get("dir")] for r in sn.get("readings") or [] if isinstance(r, dict)])
                if sn else None,
                forecast=rows or None, watch=dict(CE=watch.get("calls"), PE=watch.get("puts")) if watch else None,
                premium=flags, lab=lean, held=held)


class ReadingsLog:
    """`offer(data)` for every publication; at most one line a minute reaches the disk. Never raises."""

    def __init__(self, folder=None, suffix="", out=None, log=None):
        self.folder = folder or os.path.join(config.STATIC_DIR, "live")
        self.suffix = suffix
        self.out = out
        self.log = log or (lambda *a: None)
        self.minute = None
        self.failed = False

    def offer(self, data, now=None):
        try:
            now = now or config.now_ist()
            minute = now.strftime("%Y-%m-%d %H:%M")
            if minute == self.minute or not (555 <= now.hour * 60 + now.minute <= 930):
                return False
            self.minute = minute                       # one attempt a minute, also when it fails
            state = json.loads(data)
            if not config.is_trading_day(now.date()) or state.get("mode") != "live":
                return False
            row = line(state, self.folder, self.suffix, now.timestamp())
            if row is None or state["now"][:10] != minute[:10]:
                return False
            path = os.path.join(self.out or config.PAPER_DIR, f"readings_{minute[:10]}{self.suffix}.jsonl")
            with open(path, "a", encoding="utf-8") as f:
                f.write(json.dumps(row, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n")
            return True
        except Exception as e:
            if not self.failed:
                self.failed = True
                self.log("readings", f"minute line not written: {type(e).__name__}")
            return False
