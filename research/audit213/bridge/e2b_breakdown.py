"""Audit 213 / bridge. Where the time of one handoff goes (same fixture as e2). CPU by thread cycles."""
import ctypes, os, sys, time, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
data = HERE / "run" / "doc210" / "e2"
for name in list(os.environ):
    if name.startswith("APEX_"):
        del os.environ[name]
os.environ.update(APEX_PORT="9487", APEX_DATA=str(data), APEX_RESEARCH=str(data / "research"),
                  APEX_SUMMIT_LIVE="entry_plan_pressure", APEX_FAST="1")
sys.path.insert(0, "D:/ApexOptions"); os.chdir("D:/ApexOptions")
import numpy as np
from research.audits.doc210 import live_bridge as B
from research.audits.doc210.test_live_session import observation
e = observation()
kernel = ctypes.WinDLL("kernel32"); kernel.GetCurrentThread.restype = ctypes.c_void_p
th = kernel.GetCurrentThread(); kernel.QueryThreadCycleTime.argtypes = (ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulonglong))
_c = ctypes.c_ulonglong()
def cyc():
    kernel.QueryThreadCycleTime(th, ctypes.byref(_c)); return _c.value
c0, t0 = cyc(), time.thread_time(); x = 0
while time.thread_time() - t0 < 1.0:
    for i in range(20000): x += i * i
per_s = (cyc() - c0) / (time.thread_time() - t0)
cap = B.Capture(); cap.encode(e)
print("tracked books", len(cap.tracked), "pool members", len(cap.members), "all books", len(e.books))
buf = bytearray(B.HEADER + B.STRIDE)
def bench(label, fn, n=3000):
    fn(); a = cyc()
    for _ in range(n): fn()
    print(f"  {label:58s} {(cyc() - a) / per_s * 1e6 / n:8.1f} us CPU a call")
snap = e.ctx["entry_snap"]; raw = memoryview(snap).cast("B"); ctx = e.ctx
bench("Capture.encode (whole)", lambda: cap.encode(e))
bench("  row dict + _fields(ctx, CONTEXT) + domino", lambda: (dict(ctx=B._fields(ctx, B.CONTEXT), updates={}), B._fields(ctx.get("domino") or {}, B.DOM)))
def loop():
    for item in cap.tracked:
        n, b, before = item
        controls = b.ctl; pe = controls.get("pending_entry"); pos = b.pos; owner = controls.get("owner"); wait = bool(controls.get("takeover_wait"))
        if pe is None and pos is None and owner is None and not wait:
            count_now = len(b.trades)
            if before is not None and len(before) == 1 and before[0] == count_now:
                continue
bench("  the loop over tracked books (all flat)", loop)
row = B.orjson.loads(cap.encode(e)[0])
bench("  orjson dumps of a plain row", lambda: B.dumps(row))
bench("  eng.t.c('rec_dropped') + c('packet_errors') (fixture stub)", lambda: (int(e.t.c("rec_dropped")), int(e.t.c("packet_errors"))))
bench("copy 204,800 table bytes into the slot", lambda: buf.__setitem__(slice(B.HEADER + 2000, B.HEADER + 2000 + len(raw)), raw))
bench("get(buf, TAIL) + put(buf, HEAD)", lambda: (B.get(buf, B.TAIL), B.put(buf, B.HEAD, 5)))
bench("time.perf_counter_ns x3 + monotonic_ns", lambda: (time.perf_counter_ns(), time.perf_counter_ns(), time.perf_counter_ns(), time.monotonic_ns()))
import cProfile, pstats, io
p = B.Producer(bytearray(B.HEADER + B.STRIDE)); p.send(e); B.put(p.buf, B.TAIL, p.seq)
pr = cProfile.Profile(); pr.enable()
for _ in range(2000):
    p.send(e); B.put(p.buf, B.TAIL, p.seq)
pr.disable(); s = io.StringIO(); pstats.Stats(pr, stream=s).sort_stats("tottime").print_stats(12); print(s.getvalue()[:2600])
