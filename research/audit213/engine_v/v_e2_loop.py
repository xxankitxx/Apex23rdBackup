"""E1 (default) and E2: the real Engine._run_loop on a stand-in engine, three passes.

The stand-in comparison takes 30 ms in after_step. Printed: what _loop_stat was given.
Then the same with the proposed move applied to the function's own source text (in memory).
"""
import inspect
import os
import textwrap
import time
import types

import _env

_env.private("loop")
from apex import engine_main, feed_core, config  # noqa: E402

logs = []
engine_main.log = logs.append
engine_main.audio = types.SimpleNamespace(init=lambda log: None)
feed_core.source_hash = lambda: "verifier"


class T:
    def __init__(self):
        self.v = {"stop": 0, "lockstep": 0, "feed_state": 2, "now_ns": 0, "msgs": 0, "speed": 1.0}

    def c(self, k):
        return self.v.get(k, 0)

    def set(self, k, v):
        self.v[k] = v


class Slow:
    paused = False

    def __init__(self):
        self.calls = 0

    def after_step(self, eng, ok, t0):
        self.calls += 1
        time.sleep(0.03)


class Fake:
    mode = "live"

    def __init__(self):
        self.t, self.items, self.n, self.stat = T(), [1], 0, []
        self._shadow24 = Slow()

    def load_registry(self):
        pass

    def tick(self):
        self.n += 1
        if self.n >= 3:
            self.t.v["stop"] = 1
        return True

    def _loop_stat(self, ms):
        self.stat.append(round(ms, 1))

    def _safe(self, *a, **k):
        return None

    def stop_path(self):
        pass


# E1: the switch as main() reads it, with nothing set in the environment
os.environ.pop("APEX_SHADOW24", None)
print("E1 default: mode live, PAPER_ONLY", config.PAPER_ONLY, "-> comparison starts:",
      config.PAPER_ONLY and os.environ.get("APEX_SHADOW24", "1") != "0")
print("E1 FEED_SYNC_DISPATCH (thread boost path taken in main):", config.FEED_SYNC_DISPATCH)

a = Fake()
engine_main.Engine._run_loop(a)
print("as it stands : passes", a.n, "| after_step calls", a._shadow24.calls, "| loop_ms given to _loop_stat =", a.stat)

src = textwrap.dedent(inspect.getsource(engine_main.Engine._run_loop)).splitlines(keepends=True)
first = next(i for i, s in enumerate(src) if "The trade, save, heartbeat and dashboard cycle" in s)
last = next(i for i, s in enumerate(src) if "SHADOW 24 handoff disabled" in s)
top = next(i for i, s in enumerate(src) if "self.loop_ms = (time.perf_counter() - t0) * 1000" in s)
assert top < first < last and last - first == 7, (top, first, last)
block = src[first:last + 1]
moved = src[:top] + block + src[top:first] + src[last + 1:]
assert sorted(moved) == sorted(src)
ns = {}
exec(compile("".join(moved), "run_loop_moved", "exec"), engine_main.__dict__, ns)
b = Fake()
ns["_run_loop"](b)
print("block moved  : passes", b.n, "| after_step calls", b._shadow24.calls, "| loop_ms given to _loop_stat =", b.stat)
print("log lines:", logs[:3])
