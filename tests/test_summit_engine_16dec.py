"""15 Dec evening: conductor_summit inside the whole engine (start of day, the step, the tape, a restart).
The rules themselves are tests/test_summit_16dec.py."""
import json
import os

import numpy as np
import pytest

from apex import config, engine_main
from apex.engine import conductor as cond
from apex.engine import paper
from apex.engine import summit as S

EXP = "2026-12-22"


@pytest.fixture(autouse=True)
def _all_rules_on(monkeypatch):
    """16 Dec: the owner switched iv_line off for the live account (config.SUMMIT_RULES_OFF). These tests are of the
    rules themselves, so they run with every rule on; the switch has its own test."""
    monkeypatch.setattr(config, "SUMMIT_RULES_OFF", {})


def _rig(tag, monkeypatch, day="2026-12-16"):
    from tests import test_wp2
    monkeypatch.setattr(test_wp2, "EXP", EXP)
    return test_wp2.Rig(tag, day)


def _log_rows(name, day="2026-12-16"):
    p = os.path.join(config.PAPER_DIR, f"{name}_{day}.jsonl")
    return [json.loads(x) for x in open(p, encoding="utf-8")] if os.path.exists(p) else []


def test_engine_starts_the_day_with_summit_as_the_account_and_the_old_one_as_a_shadow(monkeypatch):
    lines = []
    monkeypatch.setattr(engine_main, "log", lambda x, *a, **k: lines.append(str(x)))
    rig = _rig("sm1", monkeypatch)
    try:
        rig.warm(25240.0)
        eng = rig.eng
        assert isinstance(eng.conductor, cond.AdaptiveConductor) and eng.conductor.policy == "summit" and eng.conductor.name == "conductor"
        assert [m["book"] for m in eng.conductor.members] == list(S.BOOKS)
        sh = eng.shadow_conductors
        assert sh["conductor_four"].policy == "four" and sh["conductor_alpha"].policy == "alpha" and "conductor" not in sh
        assert [m["book"] for m in sh["conductor_four"].members] == list(S.BOOKS[:4])
        assert all(n in eng.books for n in ("conductor", "conductor_four", "conductor_alpha") + S.BOOKS)
        assert any("CONDUCTOR_SUMMIT" in x for x in lines) and any("quiet-start rule is OFF today" in x for x in lines)
        # the tape is fed on every step with the future's price and handed to the accounts
        tp = eng.summit_tape
        assert tp is eng.ctx["summit_tape"] and tp.ok() and abs(tp.at(rig.now) - 25240.0) < 1.0
        rig.step(25260.0, 15)
        assert abs(tp.at(rig.now) - 25260.0) < 1.0 and abs(tp.at(rig.now, 60) - 25240.0) < 1.0
        assert eng.mode == "sim" and eng._summit_saved == 0.0               # only the live engine writes the files
        # an old future quote, or no future price at all (the engine then steps on the index), never reaches the tape
        k0 = tp.k
        eng._summit_feed(tp, rig.now + 5, eng.t.snapshot(), 6.0)
        eng._summit_feed(tp, rig.now + 5, eng.t.snapshot(), None)
        assert tp.k == k0
        eng._summit_feed(tp, rig.now + 5, eng.t.snapshot(), 0.2)
        assert tp.k > k0
        assert not eng.faults if hasattr(eng, "faults") else True
    finally:
        rig.close()


def test_engine_accounts_decide_a_real_trigger_each_by_its_own_rules(monkeypatch):
    """The Leader fires on an option whose volatility is 13: the summit account refuses it, the old account (the
    shadow conductor_four) takes it. A Breakout trigger is taken by all three."""
    rig = _rig("sm2", monkeypatch)
    try:
        rig.warm(25240.0)
        eng = rig.eng
        key = f"NIFTY|OPT|{EXP}|25200|CE"
        o = eng.ctx["by_key"][key]
        assert abs(o["delta"]) >= config.CONDUCTOR_MIN_DELTA
        assert abs(S.chain_iv(eng.ctx["options"], key, eng.ctx["now_s"]) - 13.0) < 0.2       # the rig prices options at 13
        paper.request_entry(eng.books[S.LEAD], eng.ctx, o, "SPOT brk")
        eng._conductor_step(eng.ctx)
        for sn, sc in eng.shadow_conductors.items():
            if sn in ("conductor_four", "conductor_alpha"):
                sc.step(eng.books[sn], eng.books, eng.ctx)
        assert "owner" not in eng.books["conductor"].ctl and "owner" not in eng.books["conductor_alpha"].ctl
        assert eng.books["conductor_four"].ctl["owner"]["book"] == S.LEAD
        blk = [x for x in _log_rows("conductor") if x["event"] == "rule_block"]
        assert len(blk) == 1 and "volatility 13." in blk[0]["why"]
        srow = [x for x in _log_rows("conductor") if x["event"] == "summit"][-1]
        assert srow["took"] is False and srow["book"] == S.LEAD and srow["iv_src"] == "1s before"
        assert eng.ctx["summit_chain"] is eng.summit_chain and len(eng.summit_chain.snaps) == S.ChainHist.KEEP
        assert not eng.summit_tape.from_open()                    # the rig starts at 10:00: the day's open is not known
    finally:
        rig.close()
    rig = _rig("sm3", monkeypatch, "2026-12-17")
    try:
        rig.warm(25240.0)
        eng = rig.eng
        o = eng.ctx["by_key"][f"NIFTY|OPT|{EXP}|25200|CE"]
        paper.request_entry(eng.books[S.BRK], eng.ctx, o, "NOISE brk")
        eng._conductor_step(eng.ctx)
        for sn in ("conductor_four", "conductor_alpha"):
            eng.shadow_conductors[sn].step(eng.books[sn], eng.books, eng.ctx)
        for acc in ("conductor", "conductor_four", "conductor_alpha"):
            assert eng.books[acc].ctl["owner"]["book"] == S.BRK, acc
        srow = [x for x in _log_rows("conductor", "2026-12-17") if x["event"] == "summit"][-1]
        assert srow["took"] is True and srow["missing"] == ["quiet_start", "jump"]  # no earlier day on file in the test tree; 17 Dec: the rig's
            # tape begins at 10:00, so the 15 minutes before it were never seen and the jump rule says so instead of reading a flat fill
        rig.step(25240.0, 30)                                                       # the engine runs on with an owner pending
        assert not rig.eng.guard.on
    finally:
        rig.close()


def test_before_its_day_the_account_is_the_old_one(monkeypatch):
    rig = _rig("sm4", monkeypatch, "2026-12-15")
    try:
        rig.warm(25240.0)
        assert type(rig.eng.conductor) is cond.Conductor
        assert {"conductor_four", "conductor_alpha"} <= set(rig.eng.shadow_conductors)
    finally:
        rig.close()


def test_live_engine_saves_the_tape_and_reads_it_back_after_a_restart(monkeypatch):
    rig = _rig("sm5", monkeypatch)
    try:
        rig.warm(25240.0)
        live = engine_main.Engine(rig.t, rig.blob, "live")
        live.load_registry()
        live.start_day("2026-12-16")
        rig.eng = live
        for px in (25240.0, 25250.0, 25260.0):
            rig.now += 1.0; rig.write(px)
            assert live.tick() is True
        live._summit_saver.join(10)                                                # 16 Dec: the save runs on its own thread
        assert os.path.exists(os.path.join(S.folder(), S.TAPE_FILE))               # the first live step saves at once
        live._summit_saved = 0.0
        rig.now += 1.0; rig.write(25270.0)
        assert live.tick() is True
        assert live._summit_saver.name == "apex-summit-save"
        live._summit_saver.join(10)
        k = live.summit_tape.k
        rows = S.read_ranges(S.folder())
        assert rows["2026-12-16"]["upto"] == k and abs(rows["2026-12-16"]["range"] - 30.0) < 1.5
        again = engine_main.Engine(rig.t, rig.blob, "live")
        again.load_registry()
        real_time = engine_main.time.time
        engine_main.time.time = lambda: rig.now + 5.0
        try:
            again.start_day("2026-12-16")
        finally:
            engine_main.time.time = real_time
        assert again.summit_tape.k == k and np.array_equal(again.summit_tape.ff[:k + 1], live.summit_tape.ff[:k + 1])
        assert isinstance(again.conductor, cond.AdaptiveConductor) and again.conductor.policy == "summit"
    finally:
        rig.close()


def test_engine_starts_the_day_even_when_summit_or_a_shadow_cannot_be_built(monkeypatch):
    """15 Dec (owner: no market-hour surprises): the plain account takes the summit account's place, a broken shadow is
    left out, the log says both, and the engine steps."""
    lines = []
    monkeypatch.setattr(engine_main, "log", lambda x, *a, **k: lines.append(str(x)))
    real = cond.AdaptiveConductor.__init__

    def broken(self, day, order, policy, name=None, **kw):
        if policy in ("summit", "alpha"):
            raise RuntimeError("cannot build " + policy)
        real(self, day, order, policy, name, **kw)
    monkeypatch.setattr(cond.AdaptiveConductor, "__init__", broken)
    rig = _rig("sm9", monkeypatch)
    try:
        rig.warm(25240.0)
        eng = rig.eng
        assert type(eng.conductor) is cond.Conductor and eng.conductor.members
        assert "conductor_alpha" not in eng.shadow_conductors and "conductor_four" in eng.shadow_conductors
        assert any("SUMMIT COULD NOT START" in x for x in lines) and any("shadow conductor_alpha: could not start" in x for x in lines)
        rig.step(25260.0, 10)
        assert not any("conductor faulted" in x for x in lines)
    finally:
        rig.close()
