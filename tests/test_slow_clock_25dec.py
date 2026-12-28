"""25 Dec: the two display helpers read a price stamped slightly ahead of a slow laptop clock as current (24 Dec, 12:50 to
15:45: four prints in five were 1 to 2 s ahead and were thrown away). Nothing here feeds a trade: the last test keeps it so."""
import re
from datetime import datetime
from pathlib import Path

import pytest

from apex import breadth_live as bl, dashboard_anchors as da

ROOT = Path(__file__).resolve().parents[1]
DAY = "2026-12-22"
T = datetime(2026, 12, 22, 10, 0, tzinfo=bl.config.IST).timestamp()


def candle(sec):
    return f"NSE,A,99,101,100,100,2,{DAY} 10:00:{sec:02d},1SEC"


def basket():
    b = bl.Basket(DAY, {"A": (100, "S")}, {"A": 1}, {"A": "A"})
    return b, b.reset("Connecting")


def test_a_candle_slightly_ahead_is_kept_as_this_moment():
    b, gen = basket()
    for i in range(4):                                  # every candle 1.4 s ahead of the clock
        now = T + i + .6
        assert b.receive(candle(i + 2), gen, now)
        assert not b.receive(candle(i + 2), gen, now + .1)                    # the same second is still a duplicate
        v = b.snapshot(now + .2)
        assert v["stocks"][0][3] == now and v["last_seen"]["A"] == now <= v["made"]
        assert v["fresh"] == 1 and v["av"]["A"][0] == T + .6
    assert b.stats["gaps"] == 0 and "future" not in b.stats


def test_a_candle_far_ahead_or_old_is_still_refused():
    b, gen = basket()
    assert not b.receive(candle(6), gen, T + .9) and b.stats["future"] == 1
    assert b.receive(candle(6), gen, T + 1.) and b.stats["future"] == 1
    b, gen = basket()
    assert not b.receive(candle(0), gen, T + 5.1) and b.stats["stale"] == 1


def option(ahead):
    it = dict(id=0, token=7, kind="opt", key=f"NIFTY|OPT|{DAY}|25000|CE", expiry=DAY, week=0, strike=25000, rr="CE")
    row = dict(ltp=91., avg=90., ttq=2500, recv_ns=int((T - .25) * 1e9), ltt=T + ahead, bid=90., ask=92., oi=65, depth_ns=0)
    return it, row


@pytest.mark.parametrize("ahead, read", [(-1., True), (1., True), (4.9, True), (5.2, False), (60., False)])
def test_option_averages_and_marks_on_a_slow_clock(ahead, read):
    it, row = option(ahead)
    marks, samples = {}, {}
    active = da.observations([it], [row], T, samples=samples, marks=marks)[0]
    assert bool(active) == bool(marks) == bool(samples) == read
    if read:
        assert marks["25000|CE"] == pytest.approx([91., min(T + ahead, T - .25)], abs=1e-3)   # never later than received


@pytest.mark.parametrize("ahead, read", [(-1., True), (1.5, True), (5.2, False)])
def test_market_context_on_a_slow_clock(ahead, read):
    a = da.Anchors.__new__(da.Anchors)
    it = dict(id=0, token=7, kind="spot", key="NIFTY|SPOT", expiry=None)
    row = dict(ltp=25000., ltt=T + ahead, recv_ns=int((T - .25) * 1e9), depth_ns=0, bid=0., ask=0., ttq=0.)
    a.items, a.open, a.month = [it], T - 2700, DAY
    out = a.market_context([row], [True], T, DAY)
    got = [v for v in out.values() if isinstance(v, dict) and "NIFTY|SPOT" in v]
    assert bool(got) == read
    if read:
        assert got[0]["NIFTY|SPOT"] == pytest.approx([25000., min(T + ahead, T - .25)], abs=1e-3)


def test_no_trading_code_reads_these_files():
    """Only the feed's launcher, the recorder, the start-up checks and the test page's own server (it writes a sample day into
    its own files, apart from the engine) may name them; no engine file does."""
    word = re.compile(r"breadth_live|dashboard_anchors|nifty_breadth")
    named = {p.relative_to(ROOT).as_posix() for p in (ROOT / "apex").rglob("*.py")
             if "__pycache__" not in p.parts and word.search(p.read_text(encoding="utf-8"))}
    assert named == {"apex/breadth_live.py", "apex/evidence_recorder.py", "apex/feed_breeze.py", "apex/gateway.py"} | (
        named & {"apex/dashboard_anchors.py", "apex/preview_server.py"})
    assert not [n for n in named if n.startswith("apex/engine")]
