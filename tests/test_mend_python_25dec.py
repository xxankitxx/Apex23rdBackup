"""25 Dec evening, the mender of python (research/ui30/break: K6-3, K6-1, K6-2, K1-7). One check for each fault, each
failed before its mend. Words on the screen and records only: no trading rule, fill or order is touched here; where a
sentence speaks of a sale, the book's own paper.check_exit is asked and the sentence must say the same."""
import datetime as dt
import os
import subprocess
from unittest.mock import Mock

import pytest

from apex import config
from apex.engine import conductor, decision_commentary as D, paper
from tests.test_pair_24dec import DAY, Desk, LOT, PULL


# ---- K6-3: while Nifty's price is old the card says what the book does ----
@pytest.fixture
def fixes_from_28(monkeypatch):
    monkeypatch.setattr(config, "LIVE_FIXES_FROM", "2026-12-28")       # as shipped on 25 Dec; the words follow the switch


def _held(name, day, now):
    """a call the book bought at 100 a few minutes ago, with the levels its own entry leaves on the trade"""
    b = paper.Book(name, config.VARIANTS[name], day)
    b.pos = {"key": "K", "id": 1, "strike": 25000.0, "rr": "CE", "expiry": "2027-01-05", "lots": 9, "qty": 9 * LOT, "slices": 1,
             "entry": 100.0, "entry_bid": 99.9, "entry_ask": 100.1, "t_in": now - 400.0, "time_in": "10:15:00", "dir": 1,
             "fut_in": 25100.0, "best": 25100.0, "trail": False, "fut_in_ltp": 25100.0, "spot_in": 25000.0, "delta_in": .5,
             "iv_in": 12.0, "why": "t", "advisors": {}, "episode": None, "ep_type": None, "peak_pts": 0.0, "best_prem": 100.0,
             "gap": False, "regime": None, "phase_in": "CTS", "signal": {}}
    b.pos.update({"orb": {"d": 1, "stop": 24900.0, "or_hi": 24999.0, "or_lo": 24900.0}} if b.p.get("entry_mode") == "orb"
                 else {"pb": {"origin": 24900.0, "rng": 80.0, "ext_px": 25080.0}})
    return b


def _ctx(now, px, spot_age, spot, opt_age):
    o = {"id": 1, "key": "K", "ltp": px, "bid": px - .1, "ask": px + .1, "age": opt_age, "delta": .5, "rr": "CE", "strike": 25000.0,
         "expiry": "2027-01-05"}
    return {"now_s": now, "now_dt": dt.datetime.fromtimestamp(now, config.IST), "fut": 25100.0, "fut_mid": 25100.0, "spot": spot,
            "spot_age": spot_age, "fut_age": 0.1, "by_key": {"K": o}, "by_id": {1: o}, "blackout": {}, "domino": {"z": 0.0},
            "book_state": {}, "straddle_watch": {}}


def _old_nifty(name, day, px, spot_age=30.0, spot=25000.0, opt_age=0.1):
    """(why the book itself sold or None, the card's headline, the card's words) with the option, bought at 100, at px"""
    now = dt.datetime.fromisoformat(day + "T10:21:40").replace(tzinfo=config.IST).timestamp()
    b = _held(name, day, now)
    pos = dict(b.pos, src=name)                                # the account's copy of the trade, named by its book
    sold = None
    for k in range(3):                                         # a sale on price is filled on the next price after it
        sold = sold or paper.check_exit(b, _ctx(now + .5 * k, px, spot_age, spot, opt_age))
    hold = {"ret_pct": px - 100.0}
    if opt_age > config.EXIT_QUOTE_STALE_S:                    # as voice.py marks an option price that is old
        hold.update(stale="old", quote_age_s=opt_age)
    out = {"hold": hold}
    said = " ".join(D._pair_holding(out, pos, _ctx(now, px, spot_age, spot, opt_age), now))
    return (sold or {}).get("reason"), out["headline"], said


@pytest.mark.parametrize("name", config.PAIR_BOOKS)
def test_from_the_live_fixes_the_card_does_not_say_only_the_clock_can_sell(fixes_from_28, name):
    sold, head, said = _old_nifty(name, "2026-12-28", 88.0)    # Nifty's price 30 s old, the option 12 % under its price
    assert sold and sold.startswith("STOP")                    # the book sells on the option's own stop
    assert "Only the clock" not in head and "no target or stop can sell" not in said


def test_opening_range_says_what_still_sells_and_what_waits(fixes_from_28):
    sold, head, said = _old_nifty("spot_orb45", "2026-12-28", 99.0)
    assert sold is None and head == "Nifty's price is old. The option's own stop still sells this trade."
    assert "The last Nifty price is 30 seconds old. Until a fresh one comes, only a sale at a Nifty level has to wait." in said
    # the book itself: Nifty under its stop of 24,900 sells only on a fresh Nifty price, the option's own stop at once
    assert _old_nifty("spot_orb45", "2026-12-28", 99.0, spot=24890.0)[0] is None
    assert _old_nifty("spot_orb45", "2026-12-28", 99.0, spot=24890.0, spot_age=0.2)[0].startswith("STOP (back through")
    assert _old_nifty("spot_orb45", "2026-12-28", 88.0, spot=24890.0)[0].startswith("STOP (premium")


def test_pullback_sells_on_the_option_alone_so_an_old_nifty_price_is_not_said(fixes_from_28):
    for px, word in ((88.0, "STOP"), (121.0, "TARGET")):       # the book itself: both of its price sales still work
        assert _old_nifty("apex_edge", "2026-12-28", px)[0].startswith(word)
    sold, head, said = _old_nifty("apex_edge", "2026-12-28", 99.0)
    assert sold is None and head == "Holding 9 lots of the 25,000 call, from Pullback."
    assert "Nifty's price" not in said and "seconds old" not in said and "It sells at the first of these: at " in said
    # the option's own price old as well: what stands is said by the option's line, and nothing waits for Nifty
    sold, head, said = _old_nifty("apex_edge", "2026-12-28", 88.0, opt_age=30.0)
    assert sold is None and head.startswith("Holding 9 lots") and "The option's last price is 30 seconds old" in said
    assert "A sale on price waits for a fresh price." in said and "Nifty's price" not in said and "Nifty price" not in said


@pytest.mark.parametrize("name", config.PAIR_BOOKS)
def test_before_the_live_fixes_the_old_words_stand_because_the_book_waited(fixes_from_28, name):
    sold, head, said = _old_nifty(name, "2026-12-24", 88.0)
    assert sold is None                                        # as it traded then: the stop waited for Nifty
    assert head == "Nifty's price is old. Only the clock can sell this trade until it returns."
    assert "The last Nifty price is 30 seconds old. Until a fresh one comes, no target or stop can sell." in said


def test_with_the_option_price_old_too_opening_range_keeps_the_old_words(fixes_from_28):
    sold, head, said = _old_nifty("spot_orb45", "2026-12-28", 88.0, opt_age=30.0)
    assert sold is None and "Only the clock can sell this trade" in head and "own stop still sells" not in head


# ---- P-1 (found while mending K6-3): an index price the engine does not trust has no age to print ----
def test_a_nifty_price_that_is_not_trusted_is_not_called_nine_thousand_million_seconds_old(fixes_from_28):
    lost = 9e9                                                 # engine_main._spot_age while the index is not trusted
    sold, head, said = _old_nifty("spot_orb45", "2026-12-28", 99.0, spot_age=lost)
    assert "9000000000" not in said and "seconds old" not in said
    assert head == "Nifty's price is not trusted. The option's own stop still sells this trade."
    assert "Until a trusted Nifty price comes, only a sale at a Nifty level has to wait." in said
    assert _old_nifty("spot_orb45", "2026-12-28", 88.0, spot_age=lost)[0].startswith("STOP (premium")     # and it does
    sold, head, said = _old_nifty("apex_edge", "2026-12-24", 88.0, spot_age=lost)                          # before the fixes
    assert sold is None and "9000000000" not in said and "seconds old" not in said
    assert head == "Nifty's price is not trusted. Only the clock can sell this trade until it is."
    assert "Until a trusted Nifty price comes, no target or stop can sell." in said


# ---- K6-1: one late answer from Node at the start must not cost the day its observer ----
def _recorder(monkeypatch, tmp_path, version):
    from apex import evidence_recorder as er
    lines = []
    r = er.Recorder(lambda key, text: lines.append((key, text)))
    proc = Mock(pid=77)
    proc.poll.return_value = 0
    monkeypatch.setattr(er.shutil, "which", lambda name: "node")
    monkeypatch.setattr(er.subprocess, "check_output", version)
    monkeypatch.setattr(er.Recorder, "directory", staticmethod(lambda: tmp_path))
    monkeypatch.setattr(er.Recorder, "observer_env", staticmethod(lambda tag: {}))
    monkeypatch.setattr(er, "StateBlob", lambda: Mock(read=lambda: (0, None)))
    monkeypatch.setattr(er.subprocess, "Popen", lambda *a, **k: proc)

    def wait(seconds):
        if seconds < 1:                                        # the started worker's own loop: end the test there
            r.done.set()
        return r.done.is_set()
    monkeypatch.setattr(r.done, "wait", wait)
    return r, lines


def test_a_check_of_node_that_fails_once_is_asked_again(monkeypatch, tmp_path):
    checks = []

    def version(cmd, **k):
        checks.append(cmd)
        if len(checks) == 1:
            raise subprocess.TimeoutExpired(cmd, k.get("timeout"))     # the laptop was busy: no answer in time
        return "v22.11.0\n"
    r, lines = _recorder(monkeypatch, tmp_path, version)
    r.run()
    assert len(checks) == 2 and not any("No session journal" in text for _, text in lines)
    assert lines == [("evidence-check", "Node.js runtime check failed. Trying again"),
                     ("evidence-retry", "Session observer interrupted after 0 s. Retrying in 30s"),
                     ("evidence", "Session observer started (process 77)")]


def test_node_gets_longer_than_three_seconds_to_answer(monkeypatch, tmp_path):
    def version(cmd, timeout=None, **k):
        if timeout < 10:                                       # 25 Dec 14:51 on the loaded laptop: over 3 s
            raise subprocess.TimeoutExpired(cmd, timeout)
        return "v22.11.0\n"
    r, lines = _recorder(monkeypatch, tmp_path, version)
    assert type(r).runtime() == ("node", "Node.js v22.11.0")


def test_a_node_that_is_not_there_is_said_once_and_not_asked_all_day(monkeypatch):
    from apex import evidence_recorder as er
    lines = []
    monkeypatch.setattr(er.shutil, "which", lambda name: None)
    r = er.Recorder(lambda key, text: lines.append((key, text)))
    monkeypatch.setattr(r.done, "wait", lambda seconds: pytest.fail("a Node that is not there is not asked again"))
    r.run()
    assert lines == [("evidence", "Node.js unavailable. No session journal")] and r.done.is_set() and r.status == "unavailable"


# ---- K6-2: a starting observer is not stopped for being slow to start ----
def test_the_first_write_waits_for_node_to_start_and_later_writes_keep_eight_seconds():
    from apex.evidence_recorder import Recorder
    r, proc = Recorder(Mock()), Mock()
    proc.poll.return_value = None
    r.worker = proc
    r._pending = proc, 100.                                    # the first publication, written while Node is still starting
    r._check_pipe(120.)                                        # beside heavy jobs Node was not reading after 8 s
    proc.terminate.assert_not_called()
    assert r.status != "stalled" and r.sent == 0
    r._check_pipe(100. + Recorder.START_LIMIT_S)               # a Node that never starts is still stopped
    proc.terminate.assert_called_once()
    assert r.status == "stalled" and f"(limit {Recorder.START_LIMIT_S:.0f} s)" in r.log.call_args.args[1]
    assert 30. <= Recorder.START_LIMIT_S <= 60. and Recorder.WRITE_LIMIT_S == 8.0
    late, proc2 = Recorder(Mock()), Mock()                     # one that has taken publications: eight seconds, as before
    proc2.poll.return_value = None
    late.worker, late.sent, late._pending = proc2, 3, (proc2, 100.)
    late.accepted_bytes = 450_000                              # 2 Jan: more than the pipe holds
    late._check_pipe(107.9)
    proc2.terminate.assert_not_called()
    late._check_pipe(108.)
    proc2.terminate.assert_called_once()


# ---- K1-7: a signal the account took and then gave up is on the list of signals not taken ----
def test_a_signal_that_got_no_price_in_time_is_listed_as_not_taken(tmp_path):
    d = Desk(tmp_path)
    d.fire(PULL)
    assert d.step()[0] == "owner"                              # the account takes the signal and waits for a price
    d.ctx["now_s"], d.q["age"] = 104., 30.                     # four seconds on: the option has not traded since
    assert paper.try_fill_entry(d.books[PULL], d.ctx) == (None, "entry lapsed: no print on 25000 CE within 3 s")
    d.step()
    assert d.cb.pos is None and "owner" not in d.cb.ctl
    assert d.rows("release")[0]["why"] == "entry lapsed: no print on 25000 CE within 3 s"     # the record keeps the book's words
    want = [("10:00:00", PULL, "CE", "25000", "no new price came in time")]
    assert [(r["time"], r["book"], r["side"], r["strike"], r["why"]) for r in d.c.refused] == want
    again = conductor.live_conductor(DAY, list(config.VARIANTS), log_dir=str(tmp_path))       # a restart reads it back
    assert [(r["time"], r["book"], r["side"], r["strike"], r["why"]) for r in again.refused] == want


def test_a_signal_the_account_could_not_pay_for_is_listed_as_not_taken(tmp_path):
    poor = Desk(tmp_path / "poor")
    os.makedirs(tmp_path / "poor")
    poor.cb.capital = 100. * LOT                               # the price fits, the charges do not
    poor.fire(PULL)
    poor.step()
    assert poor.fill(PULL) is None and poor.cb.pos is None and poor.rows("unaffordable")
    assert [(r["book"], r["side"], r["strike"], r["why"]) for r in poor.c.refused] == [
        (PULL, "CE", "25000", "the money was not enough for one lot")]


@pytest.mark.parametrize("event, why, plain", [
    ("release", "entry lapsed: no print on 25350 CE within 3 s [engine stalled 4.2 s]", "the engine was too slow to buy in time"),
    ("release", "entry lapsed: the engine looked 12.3 s after the trigger, over the 10 s limit", "the engine was too slow to buy in time"),
    ("release", "entry lapsed: data gap", "market data was interrupted"),
    ("release", "entry lapsed: kill switch", "the kill switch was on"),
    ("release", "premium ₹163.5 unaffordable", "the money was not enough for one lot"),
    ("release", "restarted without the source's pending request", "the engine restarted while it waited for a price"),
    ("release", "entry lapsed", "entry lapsed"),               # a reason with no plain form is shown as it was written
    ("rule_block", "summit: quiet start, no print yet", "summit: quiet start, no print yet")])    # a refusal keeps its own words
def test_the_reason_a_signal_was_given_up_is_in_plain_words(tmp_path, event, why, plain):
    d = Desk(tmp_path)
    d.c._log(d.ctx, event, book=PULL, rule=None, key=f"NIFTY|OPT|2026-12-29|25350|CE", trigger=100., why=why)
    assert [(r["book"], r["side"], r["strike"], r["why"]) for r in d.c.refused] == [(PULL, "CE", "25350", plain)]
