"""Verifier. Handoff cost on this thread by thread cycles (calibrated), live registry size, forecasts 84, reader in-process untimed."""
import ctypes, json, os, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; data = HERE/"run"/"doc210"/"v3"
for n in list(os.environ):
    if n.startswith("APEX_"): del os.environ[n]
os.environ.update(APEX_PORT="9497", APEX_DATA=str(data), APEX_RESEARCH=str(data/"research"), APEX_SUMMIT_LIVE="entry_plan_pressure")
sys.path.insert(0, "D:/ApexOptions"); os.chdir("D:/ApexOptions")
import numpy as np
from research.audits.doc210 import live_bridge as B
from research.audits.doc210.test_live_session import observation
k = ctypes.WinDLL("kernel32"); k.GetCurrentThread.restype = ctypes.c_void_p; T = k.GetCurrentThread(); c = ctypes.c_ulonglong()
k.QueryThreadCycleTime.argtypes = (ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulonglong))
def cyc(): k.QueryThreadCycleTime(T, ctypes.byref(c)); return c.value
a, b = time.thread_time(), cyc()
while time.thread_time()-a < 1.: pass
ghz = (cyc()-b)/(time.thread_time()-a); print("cycles/s %.2e" % ghz)
items = json.loads(Path("data/instruments.json").read_bytes())["items"]
opts = [i for i in items if i["kind"] == "opt"]; print("instruments", len(items), "options", len(opts))
e = observation(); e.key = {i["key"]: i["id"] for i in items}
e.opts = [dict(key=i["key"], id=i["id"], expiry=i["expiry"], strike=i["strike"], rr=i.get("right") or i["key"][-2:], week=0) for i in opts]
e.greek = {i["id"]: dict(iv=12.7, delta=.5, theta_min=-.21, vega=10.1, gamma=.0213) for i in opts}
buf = bytearray(B.HEADER+B.STRIDE); p = B.Producer(buf); p.send(e); B.put(buf, B.TAIL, p.seq)
junk = np.zeros(8 << 20, np.uint8)
for cold in (0, 1):
    R = {0: [], 1: []}; W = []
    for i in range(2500):
        g = i % 5 in (0, 2)
        if g: e.last_greeks += .3
        if cold: junk += 1; time.sleep(.002)
        w = time.perf_counter(); s = cyc(); p.send(e); s = cyc()-s; W.append(time.perf_counter()-w)
        B.put(buf, B.TAIL, p.seq); R[g].append(1e6*s/ghz)
    assert not p.paused, p.detail
    al = np.array(R[0]+R[1])
    print("cold" if cold else "warm", "CPU us: mean %.0f p50 %.0f p99 %.0f | plain p50 %.0f greeks p50 %.0f | wall p50 %.0f max %.0f" % (
        al.mean(), *np.percentile(al, [50, 99]), np.median(R[0]), np.median(R[1]), 1e6*np.median(W), 1e6*max(W)))
