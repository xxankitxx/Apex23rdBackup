"""Audit 213 / bridge. Every way after_step can end, on a fake Link (no worker, no engine).
Fixture: ChatGPT's observation(). Port 9487, private data folder."""
import gc, os, sys, time
from pathlib import Path
from types import SimpleNamespace as NS
HERE = Path(__file__).resolve().parent
data = HERE / "run" / "doc210" / "e7"
for name in list(os.environ):
    if name.startswith("APEX_"):
        del os.environ[name]
os.environ.update(APEX_PORT="9487", APEX_DATA=str(data), APEX_RESEARCH=str(data / "research"),
                  APEX_SUMMIT_LIVE="entry_plan_pressure", APEX_FAST="1")
sys.path.insert(0, "D:/ApexOptions"); os.chdir("D:/ApexOptions")
import psutil
from research.audits.doc210 import live_bridge as B
from research.audits.doc210.test_live_session import observation

def link(slots=2, code=None):
    l = object.__new__(B.Link)
    B.Producer.__init__(l, bytearray(B.HEADER + B.STRIDE * slots))
    l.said = []
    l.proc, l.birth, l.check_at, l.log = NS(poll=lambda: code), time.monotonic_ns(), 0., l.said.append
    return l
def state(l):
    return f"paused={l.paused} frames={l.seq} fault={B.ERROR.get(B.get(l.buf, B.FAULT))!r} detail={l.detail!r} log={l.said}"

e = observation()
print("1 worker process gone (poll() returns 1):")
l = link(code=1); l.after_step(e, True, 1.); print("  ", state(l))
for k in range(1000): l.after_step(e, True, 2. + k)
print("   1,000 more calls:", state(l), "(one log line, never switched back on)")
print("2 worker alive, last heartbeat 12.1 s old:")
l = link(); B.put(l.buf, B.HEART, time.monotonic_ns() - 12_100_000_000); l.after_step(e, True, 1.); print("  ", state(l))
print("3 worker alive, never beat, 11 s after start, then 12.1 s:")
l = link(); l.birth = time.monotonic_ns() - 11_000_000_000; l.after_step(e, True, 1.); print("   11 s:", state(l))
l.birth = time.monotonic_ns() - 12_100_000_000; l.after_step(e, True, 2.5); print("   12.1 s:", state(l))
print("4 one failed step (tick returned False) after frames were sent:")
l = link(); l.after_step(e, True, 1.); B.put(l.buf, B.HEART, time.monotonic_ns()); B.read_one(l.buf); l.after_step(e, False, 2.5); print("  ", state(l))
print("5 ring full: 160 unread frames, then one more:")
l = link(slots=B.SLOTS); B.put(l.buf, B.HEART, time.monotonic_ns())
for k in range(B.SLOTS): l.after_step(e, True, 0.5)
print("   after 160:", state(l)); l.after_step(e, True, 0.5); print("   161st:", state(l))
print("6 an exception inside the capture (context of another step):")
l = link(); e.ctx["now_s"] += 1; l.after_step(e, True, 1.); print("  ", state(l)); e.ctx["now_s"] = e.now_s
print("7 one tracked book's rule raised in the step (engine._fault('exit n01_ctl_flow')):")
l = link(); e._shadow24_faults = {"exit n01_ctl_flow"}; l.after_step(e, True, 1.); print("  ", state(l)); e._shadow24_faults = set()
print("8 registry version changes mid-session:")
l = link(); l.after_step(e, True, 1.); B.read_one(l.buf); l.after_step(e, True, 2.5); _, row, _ = B.read_one(l.buf)
print("   plain frame keys:", sorted(row)); e.reg_version += 1; l.after_step(e, True, 3.7); _, row, _ = B.read_one(l.buf)
print("   frame after the change carries:", sorted(k for k in row if k in ("registry", "greek", "initial")), state(l))
print("9 a non-Exception raised inside the capture (KeyboardInterrupt):")
l = link(); real = l.capture.encode
def boom(eng): raise KeyboardInterrupt()
l.capture.encode = boom
try:
    l.after_step(e, True, 1.); print("   contained")
except BaseException as exc:
    print("   NOT contained by live_bridge or by the engine loop's `except Exception`:", type(exc).__name__, "| paused", l.paused)
print("10 first frame after an engine restart: how many closed trades fit in one 512 KiB slot?")
import copy
trade = {k: (1766900000.123456 if k.startswith("t_") or k in ("trigger_t", "exit_trigger_t") else "2026-12-28|NIFTY|OPT|25000|CE" if k == "key"
             else "spot breakout above the opening range; pullback held" if k in ("why", "reason", "fill_in_why", "fill_out_why")
             else 123.456789) for k in B.ORDER}
for per_book in (2, 4, 6, 8, 12):
    e2 = observation()
    l = link()
    cap = B.Capture(); names = None
    cap.encode(e2); names = [n for n, _, _ in cap.tracked]
    for n in names: e2.books[n].trades.extend(copy.deepcopy(trade) for _ in range(per_book))
    l.after_step(e2, True, 1.)
    size = B.FRAME.unpack_from(l.buf, B.HEADER)[1] if l.seq else None
    print(f"   {len(names)} tracked books x {per_book} trades = {len(names) * per_book:4d} trades: json {size} bytes + 204800 table; limit {B.STRIDE - B.FRAME.size}; {state(l)[:90]}")
print("11 growth over 30,000 calls (reader keeps up):")
l = link(); me = psutil.Process(); gc.collect(); n0, r0 = len(gc.get_objects()), me.memory_info().rss
for k in range(30000):
    if k % 3 == 0: e.last_greeks += .25
    B.put(l.buf, B.HEART, time.monotonic_ns()); l.after_step(e, True, 1. + k * .1); B.put(l.buf, B.TAIL, l.seq)
gc.collect(); print(f"   objects {n0} -> {len(gc.get_objects())}, RSS {r0 / 2**20:.1f} -> {me.memory_info().rss / 2**20:.1f} MiB,", state(l)[:40])
