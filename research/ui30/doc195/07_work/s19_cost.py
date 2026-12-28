"""Cost per price, before and after, on real prices of 24 December; and what the extra parts cost where they are used.
CPU time of this thread only (thread_time), so other work on the laptop does not count, except for the disk lines, which are clock
time. Old and new take turns, best of 5."""
import os; os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import sys, json, time, copy, pickle, importlib.util, tempfile
os.environ["APEX_DATA"] = tempfile.mkdtemp(prefix="ag07_"); os.environ["APEX_PORT"] = "8907"; sys.dont_write_bytecode = True
sys.path.insert(0, "D:/ApexOptions")
import numpy as np, apex.engine
W = os.path.dirname(os.path.abspath(__file__))
def mod(n, d):
    sp = importlib.util.spec_from_file_location("apex.engine." + n, os.path.join(W, d, "strike_levels.py")); m = importlib.util.module_from_spec(sp); sys.modules["apex.engine." + n] = m; sp.loader.exec_module(m); return m
M = {"old": mod("sl_o", "orig"), "new": mod("sl_n", "new")}
z = np.load("D:/ApexOptions/research/books25dec/px/2026-12-24.npz"); K = [str(x) for x in z["keys"]]; base = int(z["base"])
ks = [i for i, k in enumerate(K) if "|OPT|" in k][:5]; L = np.round(z["a"][ks, :, 0].astype(float), 2); G = z["age"][ks] <= 5
prior = {K[i]: {"hi": 150.0, "lo": 60.0, "close": 100.0} for i in ks}
NK = len(json.load(open("D:/ApexOptions/data/learning/strike_levels.json"))["levels"]); print("contracts the engine followed on 24 December:", NK)
def feed(m, a, b, sl=None, follow=False):
    sl = sl or m.StrikeLevels("2026-12-24", prior); P = [(base + s + .7, K[i], float(L[j, s]), 540 + s // 60) for s in range(a, b) for j, i in enumerate(ks) if G[j, s]]
    add = sl.add; fo = getattr(sl, "follow", None) if follow else None; u0 = time.thread_time_ns()
    if fo:
        for x in P:
            for e in add(*x): fo(e)
    else:
        for x in P: add(*x)
    return (time.thread_time_ns() - u0) / len(P) / 1000, sl, len(P)
res = {}
for name, a, b in (("09:15 to 09:30, the range forming", 900, 1800), ("10:00 to 11:00", 3600, 7200)):
    r = {"old": [], "new": []}
    for _ in range(5):
        for k in ("old", "new"):
            warm = feed(M[k], max(900, a - 1800), a, None, True)[1] if a > 900 else None
            v, sl, n = feed(M[k], a, b, warm, True); r[k].append(v)
    res[name] = (min(r["old"]), min(r["new"]))
    print(f"{name}: micro-seconds a price, shipped {min(r['old']):.2f}, corrected with the watching {min(r['new']):.2f} ({n} prices) | a step of {NK} contracts: {min(r['old']) * NK / 1000:.2f} -> {min(r['new']) * NK / 1000:.2f} ms")
S = {k: feed(M[k], 900, 9000, None, True)[1] for k in M}
def t(f, n=3000):
    b = []
    for _ in range(5):
        u = time.thread_time_ns(); [f() for _ in range(n)]; b.append((time.thread_time_ns() - u) / n / 1000)
    return min(b)
k = K[ks[2]]; px = S["old"].s[k]["last"]; vo, vn = S["old"].view(k, px, 0), S["new"].view(k, px, 0)
print("same fields after 10:00:", vn == vo); print(f"view (each order and each photograph waits for it): shipped {t(lambda: S['old'].view(k, px, 0)):.1f}, corrected {t(lambda: S['new'].view(k, px, 0)):.1f} micro-seconds")
print(f"rows (nothing calls it yet): {t(lambda: S['new'].rows(k, px)):.1f} micro-seconds; example {json.dumps(S['new'].rows(k, px)[0])}")
big = M["new"].StrikeLevels("2026-12-24"); q = -1; big.s = {}
while len(big.s) < NK:
    q += 1; big.s.update({f"{a}{q}": copy.deepcopy(v) for a, v in S["new"].s.items()})
print(f"state of {len(big.s)} contracts for the warm file: {t(lambda: pickle.dumps(big.dump(), protocol=5), 40) / 1000:.2f} ms, {len(pickle.dumps(big.dump(), protocol=5)) / 1024:.0f} KB, once in 30 s")
e = {"t": 1798083901.698316, "key": k, "dir": "UP", "level": 76.1, "label": "OR high", "px": 81.0, "kind": "resistance", "time": "09:15:01", "strike": 25350.0, "rr": "PE"}
d = tempfile.mkdtemp(prefix="ag07_"); p1, p2 = os.path.join(d, "x.jsonl"), os.path.join(d, "y.jsonl"); line = json.dumps(e) + "\n"
def one(m):
    for _ in range(m):
        with open(p1, "a", encoding="utf-8") as f: f.write(line)
def many(m):
    with open(p2, "a", encoding="utf-8") as f: f.write(line * m)
def clock(f, n):
    b = []
    for _ in range(n): u = time.perf_counter(); f(); b.append((time.perf_counter() - u) * 1000)
    return float(np.median(b)), float(np.quantile(b, .95))
for m in (1, 2, 10, 51): print(f"writing {m} record(s) in one step, clock today: one by one {clock(lambda: one(m), 30)[0]:.2f} ms (1 in 20 over {clock(lambda: one(m), 30)[1]:.2f}), together {clock(lambda: many(m), 30)[0]:.2f} ms")
