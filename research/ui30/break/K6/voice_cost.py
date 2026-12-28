"""K6 part 1: processor time of the three things changed today that run in the engine once a second (voice.view,
commentary.update) or twice a second (publish), on the same recorded seconds, in thread cycles (QueryThreadCycleTime: other
programs on the laptop do not count). Usage: voice_cost.py TREE TAG FROM TO   (env K6_OUT)"""
import ctypes, pathlib, sys, time
K6 = pathlib.Path(__file__).resolve().parent
src = (K6 / "pub_time.py").read_text("utf-8")
k = ctypes.windll.kernel32; k.GetCurrentThread.restype = ctypes.c_void_p; k.QueryThreadCycleTime.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulonglong)]
H, C = k.GetCurrentThread(), ctypes.c_ulonglong()
def cyc():
    k.QueryThreadCycleTime(H, ctypes.byref(C)); return C.value
c0, p0 = cyc(), time.process_time()
while time.process_time() - p0 < 2: sum(range(2000))
HZ = (cyc() - c0) / (time.process_time() - p0)
def pc(): return cyc() / HZ
a = "rep('''em.Engine.step = em.Engine.run_books = _never''', '''em.Engine.step = em.Engine.run_books = _never\n_pc = time.perf_counter"
assert src.count(a) == 1
src = src.replace(a, a.replace("time.perf_counter", "PC"))
b = '"OUT": OUT}'; assert src.count(b) == 1
src = src.replace(b, '"OUT": OUT, "PC": PC}')
exec(compile(src, "pub_time.py", "exec"), {"__name__": "k6v", "__file__": str(K6 / "pub_time.py"), "PC": pc})
print(f"cycle clock {HZ/1e9:.2f} GHz; all ms above are the thread's own processor time")
