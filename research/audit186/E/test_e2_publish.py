"""Auditor E, gap 2 (finding A10): a damaged closed row through the REAL publisher. Prints; run with -s.

Real code exercised: paper.Book.stats / _stats_totals, engine_main._variant_part, Engine._slow_parts, Engine.publish
(the whole method, on the Engine.__new__ rig tests/test175_publish.py uses), Engine.tick (its own try/except and return
value), Engine._safe / _fault, Engine._publish_lead_cycle, engine_main.log (captured), Book.to_json/from_json.
NOT exercised: Engine.step (tick_nopublish is replaced by `lambda: True`), Engine._run_loop (read only), the gateway and
the page.
"""
import json
import time
from collections import Counter
from datetime import datetime
from types import SimpleNamespace as NS

import pytest

from apex import config, engine_main as em
from apex.engine import conductor, paper
from tests.test_ideas184_accounts import _round_trip
from tests.test_truefill_23dec import DAY, _account


def P(*a):
    print("  >>", *a)


def _engine(monkeypatch, books, champion):
    monkeypatch.setattr(em, "event_today", lambda *_: None)
    monkeypatch.setattr(em, "attach_quotes", lambda *_: None)
    logs = []
    monkeypatch.setattr(em, "log", logs.append)
    e = em.Engine.__new__(em.Engine)
    e.day = e.w0 = DAY
    e.now_dt, e.now_s = datetime(2026, 12, 23, 10), 1_800_000_000.
    e.mode, e.champion, e.books, e.ctx, e.lstate = "sim", champion, books, {}, {}
    e.events, e.oi_hist, e.iv_hist, e.key, e.opts, e.items = [], [], [], {}, [], [dict(kind="x", id=0, sym="S")]
    e.t = NS(c=lambda k: 0, set=lambda *a: None)
    e.m = NS(snap={"ltp": [1.], "close": [1.]}, ltp=None, change=lambda *_: None, k=0)
    e.heroes = lambda: []
    e.pressure = NS(view=lambda *_: None, chain_view=lambda *_: None)
    e.straddle = e.bank = e.lag = e.force = e.guard = NS(view=lambda *_: None)
    e.gex = NS(v=None)
    e.watch = NS(series=[], view=lambda series=False: {})
    for name in ("domino w1 loop_ms atm_iv_interp engine_ok_s last_reason advisors fut_id "
                 "_day_hi _day_lo eplog gates spot_id").split():
        setattr(e, name, None)
    e._ph, e._err_t, e._lap_t = {}, {}, 0.
    e.last_publish = -1e9
    e.frames = []
    e.blob = NS(write_state=lambda state, raw=None: e.frames.append((state, raw)))
    e.tick_nopublish = lambda: True                 # the step itself is NOT exercised here
    return e, logs


def _books():
    policy, _ = _account(DAY)
    cb = paper.Book(conductor.BOOK, {}, DAY)
    cb, policy, _, _ = _round_trip(book=cb, policy=policy)
    other, _, _, _ = _round_trip()                   # a second account book ("trial_summit"), healthy
    shadow = paper.Book("noise_brk", config.VARIANTS.get("noise_brk", {}), DAY)
    shadow.trades.append(paper.ClosedTrade(pnl_pts=2., pnl_rs=130., rr="CE", t_out=150.))
    return {cb.name: cb, other.name: other, shadow.name: shadow}


@pytest.mark.parametrize("field,how", [("pnl_rs", "missing"), ("pnl_pts", "missing"), ("pnl_rs", "None"), ("pnl_pts", "None"),
                                       ("pnl_pts", "text")])
def test_a_book_stats(field, how):
    b = _books()["noise_brk"]
    t = b.trades[0]
    if how == "missing":
        del t[field]
    else:
        t[field] = None if how == "None" else "2.0"
    for name, fn in (("Book.stats()", b.stats), ("_variant_part", lambda: em._variant_part({b.name: b}, None)),
                     ("account_basis", lambda: em.account_basis(b, True)["basis"])):
        try:
            r = fn()
            P(field, how, "->", name, "OK", (r if name != "_variant_part" else r[0])[:160] if not isinstance(r, dict) else
              {k: r[k] for k in ("trades", "wins", "pnl_pts", "pnl_rs")})
        except Exception as x:  # noqa
            P(field, how, "->", name, "RAISES", type(x).__name__, x)


def test_b_healthy_publish_runs_on_this_rig(monkeypatch):
    e, logs = _engine(monkeypatch, _books(), conductor.BOOK)
    ok = em.Engine.tick(e)
    state, raw = e.frames[-1]
    rows = json.loads(raw["variants"])
    P("healthy: tick ->", ok, "| frames", len(e.frames), "| book", {k: state["book"][k] for k in ("name", "trades", "pnl_rs")},
      "| variants rows:", [r["name"] for r in rows], "| log lines", len(logs))
    assert ok and len(e.frames) == 1 and len(rows) == 3


@pytest.mark.parametrize("which,field", [("noise_brk", "pnl_rs"), ("noise_brk", "pnl_pts"), (conductor.BOOK, "pnl_rs")])
def test_c_one_damaged_row_through_tick(monkeypatch, which, field):
    books = _books()
    e, logs = _engine(monkeypatch, books, conductor.BOOK)
    assert em.Engine.tick(e) and len(e.frames) == 1
    P(f"--- damage: book {which!r} loses {field!r} on its one closed row (champion is {conductor.BOOK!r}) ---")
    del books[which].trades[0][field]
    # (1) inside the one-second slow-part cache
    e.last_publish = -1e9
    ok = em.Engine.tick(e)
    P("tick right after the damage (slow parts cached < 1 s): ->", ok, "frames", len(e.frames), "log lines", len(logs))
    if ok:
        rows = {r["name"]: r for r in json.loads(e.frames[-1][1]["variants"])}
        P("   that frame's table still shows the damaged book as:", {k: rows[which][k] for k in ("trades", "pnl_pts", "pnl_rs")},
          "(the cached pre-damage row)")
    # (2) after the cache expires: every publish from here
    e._slow["t"] -= 5.
    n0, f0 = len(logs), len(e.frames)
    res = []
    for _ in range(20):
        e.last_publish = -1e9                        # as if PUBLISH_EVERY_S (0.5 s) had passed
        res.append(em.Engine.tick(e))
    P("20 further ticks ->", Counter(res), "| new frames", len(e.frames) - f0, "| new log lines", len(logs) - n0)
    if len(logs) > n0:
        P("each log line is a full traceback; the last one ends:")
        for ln in logs[-1].strip().splitlines()[-5:]:
            P("     ", ln[:170])
    # (3) the immediate entry/exit push goes through _safe
    e.now_s += 1
    for _ in range(3):
        em.Engine._publish_lead_cycle(e, {"_lead_push": "exit"})
    P("3 x _publish_lead_cycle('exit'): new frames", len(e.frames) - f0, "| log lines since:", logs[n0 + 20:][:3])
    # (4) does any OTHER book's state get out? (frames are whole-state: nothing partial)
    P("frames after the cache expired:", len(e.frames) - f0, "=> no book's state, healthy or not, reached blob.write_state")
    # (5) what tick did NOT run after the failing publish (same try block): the warm save
    e.mode = "live"
    e._publish_counters = lambda: (None, None)
    called = []
    e._save_warm = lambda: called.append(1)
    e._last_warm = -1e9
    e.last_publish = -1e9
    ok = em.Engine.tick(e)
    P("live mode, warm save due: tick ->", ok, "| _save_warm called:", bool(called))
    # (6) does it heal by itself?
    books[which].trades[0][field] = 0.0
    e.mode = "sim"
    e.last_publish = -1e9
    P("row repaired in memory -> tick", em.Engine.tick(e), "frames now", len(e.frames) - f0)


def test_d_restart_with_the_damaged_row_on_disk(monkeypatch):
    books = _books()
    d = json.loads(json.dumps(books["noise_brk"].to_json()))
    del d["trades"][0]["pnl_rs"]
    try:
        b2 = paper.Book.from_json(d)
        P("Book.from_json accepts the damaged row: trades", len(b2.trades), type(b2.trades[0]).__name__)
    except Exception as x:  # noqa
        P("Book.from_json RAISES", type(x).__name__, x)
        return
    books["noise_brk"] = b2
    e, logs = _engine(monkeypatch, books, conductor.BOOK)
    res = []
    for _ in range(5):
        e.last_publish = -1e9
        res.append(em.Engine.tick(e))
    P("after a restart on that file: 5 ticks ->", res, "| frames EVER published:", len(e.frames), "| log lines", len(logs))


def test_e_proposed_correction_on_a_patched_copy(monkeypatch):
    """Proposed, not applied: _variant_part gives a damaged book an explicit unreadable row and carries on; the champion
    row does the same. Here as a monkeypatch of the two call sites' behaviour, to show the other books then publish."""
    books = _books()
    real = paper.Book._stats_totals

    import math

    def good(t):
        return all(isinstance(t.get(k), (int, float)) and not isinstance(t.get(k), bool) and math.isfinite(t.get(k))
                   for k in ("pnl_pts", "pnl_rs"))

    def tolerant(self):
        try:
            return real(self)
        except (KeyError, TypeError, ValueError):
            ok = [t for t in self.trades if good(t)]
            pts = [t["pnl_pts"] for t in ok]
            wins = [x for x in pts if x > 0]
            return (None, len(self.trades), len(wins), round(sum(pts), 2), round(sum(t["pnl_rs"] for t in ok), 0),
                    round(100.0 * len(wins) / len(pts), 1) if pts else None, None, len(self.trades) - len(ok))

    real_row = paper.Book._stats_row

    def row(self, c):
        r = real_row(self, c)
        if len(c) > 7 and c[7]:
            r["unreadable"] = c[7]                    # the page must show this count beside the row
        return r

    monkeypatch.setattr(paper.Book, "_stats_totals", tolerant)
    monkeypatch.setattr(paper.Book, "_stats_row", row)
    books["noise_brk"].trades.append(paper.ClosedTrade(pnl_pts=-1., pnl_rs=-65., rr="PE", t_out=155.))
    e, logs = _engine(monkeypatch, books, conductor.BOOK)
    del books["noise_brk"].trades[0]["pnl_rs"]
    res = []
    for _ in range(3):
        e.last_publish = -1e9
        res.append(em.Engine.tick(e))
        if logs:
            P("patched: log tail", logs[-1].strip().splitlines()[-3:])
        if hasattr(e, "_slow"):
            e._slow["t"] -= 5.
    rows = {r["name"]: r for r in json.loads(e.frames[-1][1]["variants"])}
    P("patched: ticks", res, "frames", len(e.frames), "log", len(logs))
    P("patched: damaged row publishes as", rows["noise_brk"])
    P("patched: healthy rows", {k: (v["trades"], v["pnl_rs"]) for k, v in rows.items() if k != "noise_brk"})
