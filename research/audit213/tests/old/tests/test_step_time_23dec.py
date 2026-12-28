"""23 Dec: the engine's step time. The start-up memory is set aside once, after the first completed live step; the first
trade's code is imported before the open; a SLOW TICK line says how much of the step was the engine's own work."""
import gc
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import pytest

from apex import audio, config, engine_main as em

ROOT = Path(__file__).resolve().parents[1]
TRADE_PATH = ("conditions", "premium_plan", "feature_quality", "reach", "weather5", "holdtwin")


@pytest.fixture
def unfreeze():
    yield
    gc.unfreeze()


def test_settle_memory_keeps_later_collections_off_the_startup_objects(unfreeze):
    gc.unfreeze()
    keep = [{"row": [k]} for k in range(5000)]
    em._settle_memory()
    assert gc.get_freeze_count() >= 10000                      # the dicts and the lists inside them
    assert not any(o is keep[0] for o in gc.get_objects())     # a collection no longer walks them
    assert keep[-1] == {"row": [4999]}


class _Table:
    def __init__(self, steps):
        self.steps, self.done = steps, 0

    def c(self, field):
        return {"stop": self.done >= self.steps, "speed": 1.0}.get(field, 0)


def _loop(monkeypatch, mode, oks, settle):
    e = object.__new__(em.Engine)
    e.mode, e.t, e.items, e.now_dt, e._ph = mode, _Table(len(oks)), [1], datetime.now(config.IST), None
    e._err_t = {}
    seen = []

    def tick():
        ok = oks[e.t.done]
        e.t.done += 1
        seen.append("ok" if ok else "failed")
        return ok
    monkeypatch.setattr(audio, "init", lambda log: "")
    monkeypatch.setattr(em, "log", lambda *a: None)
    monkeypatch.setattr(em.time, "sleep", lambda s: None)
    monkeypatch.setattr(em, "_settle_memory", lambda: (seen.append("settled"), settle()))
    e.tick, e.load_registry, e.stop_path = tick, lambda: None, lambda: seen.append("stopped")
    e._loop_stat = lambda ms: None
    e._run_loop()
    return seen


def test_live_loop_settles_once_and_only_after_a_completed_step(monkeypatch):
    assert _loop(monkeypatch, "live", [False, True, True, True], lambda: None) == [
        "failed", "ok", "settled", "ok", "ok", "stopped"]
    assert _loop(monkeypatch, "sim", [True, True], lambda: None) == ["ok", "ok", "stopped"]


def test_a_failure_to_settle_never_stops_the_engine(monkeypatch):
    assert _loop(monkeypatch, "live", [True, True], lambda: 1 / 0) == ["ok", "settled", "ok", "stopped"]


def test_trade_path_code_is_loaded_at_the_start(tmp_path):
    code = ("import sys; from apex import engine_main as em; assert em._preload_trade_path() is True; "
            f"assert all('apex.engine.' + m in sys.modules for m in {TRADE_PATH!r}); "
            "sys.modules['apex.engine.reach'] = None; import apex.engine; del apex.engine.reach; "
            "assert em._preload_trade_path() is False; print('OK')")
    import os
    env = dict(os.environ, APEX_DATA=str(tmp_path))
    r = subprocess.run([sys.executable, "-B", "-c", code], cwd=ROOT, env=env, capture_output=True, text=True, timeout=120)
    assert r.returncode == 0 and "OK" in r.stdout, r.stderr[-2000:]


@pytest.mark.parametrize("mode,cpu,said", [("live", 47.0, True), ("live", None, False), ("sim", 47.0, False)])
def test_slow_tick_line_says_how_much_was_the_engines_own_work(monkeypatch, mode, cpu, said):
    lines = []
    monkeypatch.setattr(em, "log", lambda x: lines.append(x))
    e = object.__new__(em.Engine)
    e.mode, e._ph, e.now_dt, e._one_cpu, e._books_cpu, e._pub_tick = mode, {"step:market": 1.377}, datetime.now(config.IST), None, None, None
    e._err_t, e.t = {}, _Table(1)
    if cpu is not None:
        e._thread_ms = cpu
    e._loop_stat(1432.0)
    slow = [x for x in lines if x.startswith("SLOW TICK 1432 ms")]
    assert len(slow) == 1 and "market 1377" in slow[0] and " · save lag" in slow[0]
    assert ("engine's own processor time 47 ms" in slow[0]) is said
