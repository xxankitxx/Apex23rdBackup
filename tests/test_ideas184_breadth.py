"""docs/183 C-04 (last paragraph) and H-07 (stocks): the stock process's
sampler exception path and the late-candle count. Synthetic clocks, tables and
samplers only. No socket, engine, broker or shared memory."""
import io
import json
import sys
from datetime import datetime
from types import SimpleNamespace

import pytest

from apex import breadth_live as cash
from apex.option_swings import OptionSwings

DAY = "2026-12-22"
T = datetime(2026, 12, 22, 10, tzinfo=cash.config.IST).timestamp()
EXP = "2026-12-29"
KEY = EXP + "|25000|CE"


def feed(swings, seconds):
    for s in seconds:
        swings.update(s, EXP, 1, {KEY: (11, 100. + s / 100, 100., 1000. + s)})


def test_one_exception_keeps_completed_minutes_and_marks_the_hole():
    helper = SimpleNamespace(swings=OptionSwings())
    feed(helper.swings, range(0, 190))                 # minutes 0, 1 and 2 complete; minute 3 is open
    day = helper.swings.days[KEY]
    before = dict(day.bars)
    assert sorted(before) == [0, 1, 2] and day.cur is not None
    assert cash._keep_sampler(helper, False) is helper
    assert helper.swings.days[KEY] is day and day.bars == before    # completed minutes untouched
    assert day.cur is None and day.at is None                       # the open minute is discarded
    assert day.why == "sampler exception" and day.breaks == 1       # and the hole is on record
    assert helper.swings.tracks == {} and helper.swings.last is None
    # Ten seconds later the same sampler resumes. The broken minute never becomes a bar.
    feed(helper.swings, range(200, 365))
    assert sorted(day.bars) == [0, 1, 2, 4, 5] and {k: day.bars[k] for k in before} == before


def test_a_repeat_failure_or_an_unsafe_sampler_is_rebuilt_as_before():
    good = SimpleNamespace(swings=OptionSwings())
    assert cash._keep_sampler(good, True) is None                   # second failure, no good read between
    assert cash._keep_sampler(None, False) is None
    assert cash._keep_sampler(SimpleNamespace(), False) is None     # nothing to interrupt
    def boom(why):
        raise RuntimeError("no")
    assert cash._keep_sampler(SimpleNamespace(swings=SimpleNamespace(interrupt=boom)), False) is None


def run(monkeypatch, tmp_path, cycles, sample, table=None, legacy=False):
    """The real publisher loop. Two seconds of both clocks per cycle."""
    clock = [T, 100.]
    outcomes = iter([True] * cycles + [False])
    captured, built, cuts = [], [], []

    class Stop:
        def is_set(self):
            return False

        def set(self):
            pass

        def wait(self, delay):
            clock[0] += 2
            clock[1] += 2

    def write(path, data, **kw):
        captured.append(json.loads(data))
        return True

    def anchors(day):
        built.append(day)
        me = SimpleNamespace(sample=lambda t: sample(len(built), t))
        if not legacy:
            me.swings = SimpleNamespace(interrupt=cuts.append)
        return me

    monkeypatch.setattr(cash, "publication_path", lambda: tmp_path / "test.json")
    monkeypatch.setattr(cash, "roster", lambda: {})
    monkeypatch.setattr(cash, "resolve", lambda *_: ({}, {}))
    monkeypatch.setattr(cash, "parent_open", lambda _: next(outcomes))
    monkeypatch.setattr(cash, "threading", SimpleNamespace(Event=Stop, Lock=cash.threading.Lock))
    monkeypatch.setattr(cash, "time", SimpleNamespace(time=lambda: clock[0], monotonic=lambda: clock[1],
                                                    time_ns=lambda: 1))
    monkeypatch.setattr(cash.config, "LOG_DIR", tmp_path)
    monkeypatch.setattr(cash.config, "now_ist", lambda: datetime.fromisoformat(DAY))
    monkeypatch.setattr(cash.fsutil, "write_text", write)
    monkeypatch.setitem(sys.modules, "apex.table", SimpleNamespace(
        Table=table or (lambda: SimpleNamespace(close=lambda: None))))
    monkeypatch.setitem(sys.modules, "apex.dashboard_anchors", SimpleNamespace(Anchors=anchors))
    for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS"):
        monkeypatch.setenv(key, "1")
    cash.main(io.BytesIO(json.dumps(dict(bytes=1, day=DAY, auth={})).encode() + b"\nx"))
    return captured, built, cuts


def test_loop_one_injected_exception_keeps_the_sampler(monkeypatch, tmp_path):
    calls = []

    def sample(generation, table):
        calls.append(generation)
        if len(calls) == 2:
            raise RuntimeError("injected")
        return {"marks": {"x": 1}}

    out, built, cuts = run(monkeypatch, tmp_path, 9, sample)
    assert built == [DAY]                               # one sampler for the whole run
    assert cuts == ["sampler exception"]                # its history was cut once, not thrown away
    assert [p["anchor_status"] for p in out] == ["Ready"] + ["Sampler retry pending"] * 5 + ["Ready"] * 3
    assert out[1]["anchors"] is None and out[5]["anchors"] is None  # nothing is published from the failed read
    assert out[6]["anchors"] == {"marks": {"x": 1}}                 # ten seconds later, as before
    assert [(p["sampler_errors"], p["sampler_kept"]) for p in out] == [(0, 0)] + [(1, 1)] * 8
    assert calls == [1] * 5                             # no extra reads: the retry delay is unchanged


def test_loop_two_failures_running_rebuild_the_sampler(monkeypatch, tmp_path):
    calls = []

    def sample(generation, table):
        calls.append(generation)
        if len(calls) in (2, 3):
            raise RuntimeError("injected")
        return {"marks": {"x": 1}}

    out, built, cuts = run(monkeypatch, tmp_path, 13, sample)
    assert built == [DAY, DAY] and cuts == ["sampler exception"]
    assert calls == [1, 1, 1, 2, 2]
    assert (out[-1]["sampler_errors"], out[-1]["sampler_kept"]) == (2, 1)
    assert out[-1]["anchor_status"] == "Ready"


def test_loop_sampler_without_interrupt_is_rebuilt(monkeypatch, tmp_path):
    calls = []

    def sample(generation, table):
        calls.append(generation)
        if len(calls) == 2:
            raise RuntimeError("injected")
        return {"marks": {}}

    out, built, cuts = run(monkeypatch, tmp_path, 9, sample, legacy=True)
    assert built == [DAY, DAY] and cuts == []
    assert (out[-1]["sampler_errors"], out[-1]["sampler_kept"]) == (1, 0)
    assert out[-1]["anchor_status"] == "No current marks"


def test_loop_a_table_that_cannot_open_never_touches_the_sampler(monkeypatch, tmp_path):
    opened = []

    def table():
        opened.append(1)
        if len(opened) in (2, 3):
            raise OSError("shared memory not there")
        return SimpleNamespace(close=lambda: None)

    calls = []

    def sample(generation, t):
        calls.append(generation)
        if len(calls) == 2:
            raise RuntimeError("injected")              # closes the table; the next two opens fail
        return {"marks": {"x": 1}}

    out, built, cuts = run(monkeypatch, tmp_path, 19, sample, table=table)
    assert built == [DAY]                               # the sampler was never entered by those failures
    assert cuts == ["sampler exception"]                # only the read that really failed cut it
    assert (out[-1]["sampler_errors"], out[-1]["sampler_kept"]) == (3, 3)
    assert out[-1]["anchor_status"] == "Ready" and len(opened) == 4


def test_late_candles_are_counted_in_the_packet_the_page_already_reads():
    b = cash.Basket(DAY, {"A": (100., "index")}, {"A": "4.1!1"}, {"A": "A"})
    g = b.reset("Connecting to 1-second candles")
    row = "NSE,A,1,2,2,2,10,2026-12-22 10:00:%02d,1SEC"
    assert b.receive(row % 0, g, T + 5.0) is True                   # five seconds late is accepted
    assert b.receive(row % 1, g, T + 1 + 5.01) is False             # a hair over is refused for good
    assert b.receive(row % 2, g, T + 2 + 9.0) is False
    snap = b.snapshot(T + 6)
    assert cash.MAX_AGE == 5.0
    assert snap["stats"]["stale"] == 2 and snap["stats"]["accepted"] == 1
    assert snap["cash_health"]["A"][3] == "stale"                   # the name's latest outcome
    assert snap["stocks"][0][3:] == [T, 2.0]                        # the refused prices never reach the page
