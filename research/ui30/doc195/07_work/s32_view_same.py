"""Could the correction change ANY number that reaches the photograph of an order or the trade's own record? Feed 24 December to
the shipped and the corrected class and compare view() for every contract at every second. argv: day, and compare only every n-th second (the
prices are always all fed), and the second to start at (empty, as after a restart)."""
import os; os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import sys, importlib.util, tempfile, time
os.environ["APEX_DATA"] = tempfile.mkdtemp(prefix="ag07_"); os.environ["APEX_PORT"] = "8907"; sys.dont_write_bytecode = True
sys.path.insert(0, "D:/ApexOptions")
import numpy as np, apex.engine
W = os.path.dirname(os.path.abspath(__file__))
def mod(n, d):
    sp = importlib.util.spec_from_file_location("apex.engine." + n, os.path.join(W, d, "strike_levels.py")); m = importlib.util.module_from_spec(sp); sys.modules["apex.engine." + n] = m; sp.loader.exec_module(m); return m
O, N = mod("sl_o", "orig"), mod("sl_n", "new"); day, step = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1; start = int(sys.argv[3]) if len(sys.argv) > 3 else 900
z = np.load(f"D:/ApexOptions/research/books25dec/px/{day}.npz"); K = [str(x) for x in z["keys"]]; base = int(z["base"])
ks = [i for i, k in enumerate(K) if "|OPT|" in k]; L = {i: np.round(z["a"][i, :, 0].astype(float), 2).tolist() for i in ks}; G = {i: (z["age"][i] <= 5).tolist() for i in ks}
prior = {K[i]: {"hi": 1.3 * L[i][960] if L[i][960] == L[i][960] else 150.0, "lo": .8 * L[i][960] if L[i][960] == L[i][960] else 60.0, "close": 100.0} for i in ks}
a, b = O.StrikeLevels(day, prior), N.StrikeLevels(day, prior); n = diff = mark = 0; F = ("px", "res", "sup", "room_up_pct", "room_dn_pct"); t0 = time.time()
end = 900 + 390 * 60
for s in range(start, end):
    hm = 540 + s // 60; t = base + s + .7
    for i in ks:
        if not G[i][s] or not L[i][s] > 0: continue
        a.add(t, K[i], L[i][s], hm); b.add(t, K[i], L[i][s], hm)
        if s % step: continue
        x, y = a.view(K[i], L[i][s], t), b.view(K[i], L[i][s], t); n += 1
        diff += any(x[f] != y[f] for f in F) or set(y) - set(F) - {"or_so_far"} != set(); mark += "or_so_far" in y
        if ("or_so_far" in y) != (hm < 570): diff += 1
    if time.time() - t0 > 50: end = s; print("stopped at second", s); break
print(day, "every", step, "s, seconds", start, "to", end, "views compared", n, "| different", diff, "| marked 'range so far'", mark, "| tomorrow's file the same:", a.dump_day() == b.dump_day())
