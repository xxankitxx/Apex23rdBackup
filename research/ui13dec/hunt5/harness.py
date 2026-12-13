import os, sys, time, threading, json, types, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["APEX_DATA"] = os.path.join(HERE, "d"); os.environ["APEX_PORT"] = "8810"
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
from apex import config, fsutil
assert config.DATA_DIR.startswith(HERE)
from apex.engine import indpanel as ipm, moneymap as mmm, tradecard as tcm
ipm.LIVE_DIR = os.path.join(HERE, "live")
print("1 live_name:", ipm.live_name("trade_card"), ipm.live_name("x", 8780), ipm.live_name("x", "8792"), ipm.live_name("x", 8792.0))
import re
from apex import gateway
for n in ("trade_card_8810.json","money_map.json","forecast_lab_8792.json","agree_8792.json.123.tmp","indicators_08792.json","shadow_books_.json"):
    print("  _LIVE_RE", n, bool(gateway._LIVE_RE.match(n)))
print("2 empty state frame the gateway sends before the engine's first blob:", gateway.with_ages(b"{}"))

# 3 money map: the '30 min' figures in the first half hour and after a restart
chain = {str(k): {"call": 1e6, "put": 1e6} for k in range(25000, 26050, 50)}
q = {(k, rr): 100.0 for k in range(25000, 26050, 50) for rr in ("CE", "PE")}
mm = mmm.Live("2026-12-14", "2026-12-15")
for m, F in ((0, 25500.0), (1, 25510.0), (2, 25560.0)):
    v = mm.minute(m, F, chain, q, 10.0)
print("3 at 09:18 (3 minutes of history) f30 =", v["f30"], " call near_oi_chg30 =", v["call"]["near_oi_chg30"])
chain2 = {k: {"call": 2e6, "put": 1e6} for k in chain}
mm2 = mmm.Live("2026-12-14", "2026-12-15", dict(mm.book), mm.book_from)   # a restart: the saved book comes back, oi0 does not
v2 = mm2.minute(200, 25560.0, chain2, q, 10.0)
r = next(r for r in v2["rows"] if r["atm"])
print("  restart at minute 200 with call OI doubled since the open: 'today' column d_oi =", r["c"]["d_oi"])

# 4 trade card build with awkward input
tk = tcm.Tracker("2026-12-14"); tk.note(v)
def tryb(name, view, trade, **kw):
    try:
        out = ipm._clean(tcm.build(view, tk, trade, **kw)); json.dumps(out, allow_nan=False); print("  build", name, "ok ready=", out.get("ready"))
    except Exception as e:
        print("  build", name, "RAISED", repr(e))
good = {"side": "CE", "strike": 25550, "entry": 100.0, "book": "ts_c20_9y", "key": "k|1", "time_in": "09:18:05", "name": "k"}
print("4")
tryb("good", v, good, gain_pct=1.0, held_s=30.0, entry_m=2)
tryb("no view", None, good)
tryb("view not ok", mmm.Live("d","e").v, good)
tryb("strike None", v, dict(good, strike=None, key="a"))
tryb("side None", v, dict(good, side=None, key="b"))
tryb("entry None", v, dict(good, entry=None, key="c"))
tryb("book None", v, dict(good, book=None, key="d"))
tryb("empty trade", v, {})
tryb("nan gain", v, dict(good, key="e"), chance={"p": float("nan")}, gain_pct=float("nan"), held_s=100.0)
tryb("chance no band", v, dict(good, key="f"), chance={"p": 55.0}, gain_pct=2.0, held_s=100.0)
tryb("chance band None fields", v, dict(good, key="g"), chance={"p": 55.0, "band": {"lo": 50, "hi": 60, "happened": None, "n": 3}}, gain_pct=2.0, held_s=100.0)

# 5 a writer whose target is held open by a reader that does not share delete (Defender, an editor)
import ctypes, ctypes.wintypes as W
k32 = ctypes.WinDLL("kernel32", use_last_error=True)
k32.CreateFileW.restype = W.HANDLE
k32.CreateFileW.argtypes = [W.LPCWSTR, W.DWORD, W.DWORD, ctypes.c_void_p, W.DWORD, W.DWORD, W.HANDLE]
def hold(path, secs):
    h = k32.CreateFileW(path, 0x80000000, 0x1, None, 3, 0x80, None)   # GENERIC_READ, FILE_SHARE_READ only, OPEN_EXISTING
    assert h != W.HANDLE(-1).value, ctypes.get_last_error()
    threading.Timer(secs, lambda: k32.CloseHandle(W.HANDLE(h))).start()
p = os.path.join(ipm.LIVE_DIR, ipm.live_name("trade_card"))
ipm.write_json(p, {"ok": True, "held": True, "trade": {"side": "CE"}})
hold(p, 5.0)
t = time.perf_counter()
try:
    ipm.write_json(p, dict(tcm.FLAT)); print("5 FLAT write ok after", round(time.perf_counter() - t, 2), "s")
except Exception as e:
    print("5 FLAT write on the calling thread blocked", round(time.perf_counter() - t, 2), "s then raised", repr(e)[:70])
print("  file still says:", open(p).read(), "| left behind:", [f for f in os.listdir(ipm.LIVE_DIR)])
time.sleep(5.5)
print("  fsutil stats:", fsutil.STATS)
