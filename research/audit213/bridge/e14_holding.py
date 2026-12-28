"""Audit 213 / bridge. Capture cost when the tracked books HOLD positions (state tuple path), against all flat.
Same fixture and cycle clock as e2b. 3,000 calls each."""
import ctypes, os, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
data = HERE / "run" / "doc210" / "e2"
for name in list(os.environ):
    if name.startswith("APEX_"):
        del os.environ[name]
os.environ.update(APEX_PORT="9487", APEX_DATA=str(data), APEX_RESEARCH=str(data / "research"),
                  APEX_SUMMIT_LIVE="entry_plan_pressure", APEX_FAST="1")
sys.path.insert(0, "D:/ApexOptions"); os.chdir("D:/ApexOptions")
from research.audits.doc210 import live_bridge as B
from research.audits.doc210.test_live_session import observation, NOW, CALL
kernel = ctypes.WinDLL("kernel32"); kernel.GetCurrentThread.restype = ctypes.c_void_p
th = kernel.GetCurrentThread(); kernel.QueryThreadCycleTime.argtypes = (ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulonglong))
_c = ctypes.c_ulonglong()
def cyc():
    kernel.QueryThreadCycleTime(th, ctypes.byref(_c)); return _c.value
c0, t0 = cyc(), time.thread_time(); x = 0
while time.thread_time() - t0 < 1.0:
    for i in range(20000): x += i * i
per_s = (cyc() - c0) / (time.thread_time() - t0)
def run(label, e, n=3000):
    p = B.Producer(bytearray(B.HEADER + B.STRIDE)); p.send(e); B.put(p.buf, B.TAIL, p.seq)
    a = cyc()
    for _ in range(n):
        p.send(e); B.put(p.buf, B.TAIL, p.seq)
    assert not p.paused, p.detail
    print(f"  {label:46s} {(cyc() - a) / per_s * 1e6 / n:7.1f} us CPU a send ({n} sends)")
e = observation(); run("all 46 tracked books flat", e)
e = observation(); cap = B.Capture(); cap.encode(e)
for name, b, _ in cap.tracked:
    b.pos = dict(t_in=NOW, key=CALL, qty=975, entry=101.9, src=name, fill_entry=101.93, buy_fee=68.37, fill_in="book", best=3.0, peak_pts=12.0)
run("all 46 tracked books holding a position", e)
for name, b, _ in cap.tracked:
    b.ctl["owner"] = dict(t=NOW, key=CALL, book="apex_edge")
run("all 46 holding and owned (conductor state)", e)
