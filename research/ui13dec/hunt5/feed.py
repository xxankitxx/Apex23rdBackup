import os, sys, time, threading, types, datetime, ctypes, ctypes.wintypes as W
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["APEX_DATA"] = os.path.join(HERE, "d"); os.environ["APEX_PORT"] = "8810"
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
from apex import config
assert config.DATA_DIR.startswith(HERE)
import numpy as np
from apex.engine import indpanel as ipm, moneymap as mmm, tradecard as tcm
ipm.LIVE_DIR = os.path.join(HERE, "live")
from apex import engine_main as em
k32 = ctypes.WinDLL("kernel32", use_last_error=True); k32.CreateFileW.restype = W.HANDLE
k32.CreateFileW.argtypes = [W.LPCWSTR, W.DWORD, W.DWORD, ctypes.c_void_p, W.DWORD, W.DWORD, W.HANDLE]
def hold(path, secs):
    h = k32.CreateFileW(path, 0x80000000, 0x1, None, 3, 0x80, None)
    threading.Timer(secs, lambda: k32.CloseHandle(W.HANDLE(h))).start()
p = os.path.join(ipm.LIVE_DIR, ipm.live_name("trade_card"))
now = datetime.datetime(2026, 12, 14, 10, 0, 0); now_s = now.timestamp()
champ = types.SimpleNamespace(name="ts_c20_9y", pos={"key": "NIFTY|25550|CE", "t_in": now_s - 100, "time_in": "09:58:20", "entry": 100.0, "last": 104.0, "rr": "CE", "strike": 25550}, trades=[])
E = types.SimpleNamespace(mode="replay", day="2026-12-14", books={"c": champ}, champion="c", now_dt=now, TRADECARD_EVERY_S=5.0)
feed = lambda t: em.Engine._tradecard_feed(E, t, True)
feed(now_s); print("held card written:", open(p).read()[:60], "| _tc_err:", getattr(E, "_tc_err", None))
champ.pos = None                      # the trade closes; a scanner holds the file for 4 s at that moment
hold(p, 4.0)
t = time.perf_counter()
try: feed(now_s + 1)
except Exception as e: print("step thread blocked %.2f s, then %r" % (time.perf_counter() - t, e))
time.sleep(4.2)
for i in range(2, 30): feed(now_s + i)          # the lock is long gone; 28 more seconds of the engine
print("28 s after the lock cleared the file still says:", open(p).read()[:60], "| _tc_held =", E._tc_held)
# cost of the copy the money-map feed does on the step thread
n = 22500
for cols in (120, 400):
    L = types.SimpleNamespace(i=n - 1, col={(25000 + 50 * (j // 2), "CE" if j % 2 else "PE"): j for j in range(cols)},
                              bid=np.full((n, cols), 100.0), ask=np.full((n, cols), 101.0), oi=np.full((n, cols), 1e6))
    t = time.perf_counter()
    for _ in range(50): mmm.quotes_of(L); mmm.oi_of(L)
    print(cols, "option columns: quotes_of + oi_of = %.2f ms" % ((time.perf_counter() - t) / 50 * 1e3))
