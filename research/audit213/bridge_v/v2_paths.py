"""Verifier. In-process, no worker. python v2_paths.py [copy]"""
import json, os, sys, time, subprocess
from types import SimpleNamespace as NS
from pathlib import Path
HERE = Path(__file__).resolve().parent
data = HERE/"run"/"doc210"/"v2"
for n in list(os.environ):
    if n.startswith("APEX_"): del os.environ[n]
os.environ.update(APEX_PORT="9497", APEX_DATA=str(data), APEX_RESEARCH=str(data/"research"), APEX_SUMMIT_LIVE="entry_plan_pressure")
sys.path.insert(0, "D:/ApexOptions"); os.chdir("D:/ApexOptions")
import research.audits as ra
if "copy" in sys.argv: ra.__path__ = [str(HERE/"copy/research/audits")]
from research.audits.doc210 import live_bridge as B
from research.audits.doc210.test_live_session import observation
print(B.__file__, "stride", B.STRIDE)
def mk(buf, e_age=0):
    l = object.__new__(B.Link); B.Producer.__init__(l, buf); l.proc = NS(poll=lambda: None)
    l.birth = time.monotonic_ns()-int(e_age*1e9); l.check_at = 0.; l.said = []; l.log = l.said.append; return l
# 1 thresholds, no beat
for age in (11.5, 12.5, 299, 301):
    l = mk(bytearray(B.HEADER+B.STRIDE*2), age); l.after_step(observation(), True, time.perf_counter()); print("no beat age", age, "->", l.said, "seq", l.seq)
# 2 ring full, and no return after the reader catches up
buf = bytearray(B.SIZE); l = mk(buf); B.put(buf, B.HEART, time.monotonic_ns()); e = observation()
n = 0
while not l.paused: l.after_step(e, True, time.perf_counter()); n += 1
print("unread stop at call", n, l.said)
while B.read_one(buf): pass
B.put(buf, B.HEART, time.monotonic_ns())
for _ in range(50): l.after_step(e, True, time.perf_counter())
print("after the reader caught up: seq", l.seq, "paused", l.paused)
del buf, l
# 3 real closed trades
for day in ("2026-12-22", "2026-12-23", "2026-12-24"):
    books = json.loads(Path(f"data/paper/{day}.json").read_bytes()); books = books.get("books", books)
    e = observation(); c = B.Capture(); c.encode(e); n = 0
    for name, b, _ in c.tracked:
        t = (books.get(name) or {}).get("trades") or []; b.trades.extend(t); n += len(t)
    enc = B.Capture().encode(e)
    p = B.Producer(bytearray(B.HEADER+B.STRIDE)); p.send(e)
    print(day, "tracked", len(c.tracked), "trades", n, "json", len(enc[0]), "table", len(enc[1]), "limit", B.STRIDE-24, "sent", p.seq, p.detail)
# 6 worker that does not die within 2 s of terminate
class P:
    def wait(self, timeout): raise subprocess.TimeoutExpired(["python","-m","live_worker","wnsm_x"], timeout)
    def terminate(self): pass
l = mk(bytearray(B.HEADER+B.STRIDE)); l.proc = P(); l._release = lambda: print("released")
try: l.close(); print("close ok", l.said)
except Exception as x: print("close raised", type(x).__name__, x)
