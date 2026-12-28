"""E2: does the engine's own loop time (the figure _loop_stat, SLOW TICK and the perf log get) include the handoff?
The real Engine._run_loop, three passes, the step replaced by a no-op and the comparison by one that takes 30 ms.
First with apex/engine_main.py as it stands, then with my copy that has the block moved (engine_main_fixed_copy.py)."""
import importlib.util, os, sys, tempfile, time
ROOT = "D:/ApexOptions"
sys.path.insert(0, ROOT)
os.environ.update(APEX_PORT="9481", APEX_DATA=tempfile.mkdtemp(prefix="la_", dir=ROOT + "/research/audit213/engine"))
import apex.engine_main as now_mod
spec = importlib.util.spec_from_file_location("apex.engine_main_fixed", ROOT + "/research/audit213/engine/engine_main_fixed_copy.py")
fixed_mod = importlib.util.module_from_spec(spec); fixed_mod.__package__ = "apex"; spec.loader.exec_module(fixed_mod)

class Table:
    def __init__(self): self.stop = 0
    def c(self, k): return self.stop if k == "stop" else {"speed": 1.0, "feed_state": 2}.get(k, 0)
    def set(self, *a): pass

class Slow:
    paused = False
    def after_step(self, eng, ok, t0): time.sleep(0.030)

def run(mod):
    mod.log = lambda *a: None
    mod.audio.init = lambda log: None
    e = mod.Engine.__new__(mod.Engine)
    e.mode, e.t, e.items, e._shadow24, seen, n = "live", Table(), [1], Slow(), [], [0]
    e.load_registry = lambda: None
    def tick():
        n[0] += 1
        if n[0] >= 3: e.t.stop = 1
        return True
    e.tick = tick
    e._loop_stat = lambda ms: seen.append(round(ms, 1))
    e._safe = lambda name, fn, default=None: None
    e.stop_path = lambda: None
    e._run_loop()
    return seen

print("as it stands : loop_ms seen by the engine's time account =", run(now_mod), "(the 30 ms handoff is missing)")
print("block moved  : loop_ms seen by the engine's time account =", run(fixed_mod))
