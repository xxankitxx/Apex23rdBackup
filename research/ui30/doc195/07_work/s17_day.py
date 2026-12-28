"""24 December, archive contracts, this class only: the shipped class and the corrected one, both with the 12:50 restart as it was
(empty after it) and, for the corrected class, with the restart mended. Writes what the engine would write (strikes within 150
points of the index), counts, file sizes. argv[1] = old | new | keep (new, state kept over the restart) | rearm (keep, and a
level that was won back may break again: only to count how many more records that would be)."""
import os; os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import sys, json, pickle, importlib.util, tempfile
os.environ["APEX_DATA"] = tempfile.mkdtemp(prefix="ag07_"); os.environ["APEX_PORT"] = "8907"; sys.dont_write_bytecode = True
sys.path.insert(0, "D:/ApexOptions")
import numpy as np
import apex.engine
mode, day, before = sys.argv[1], "2026-12-24", "2026-12-23"
W = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("apex.engine.sl_x", os.path.join(W, "orig" if mode == "old" else "new", "strike_levels.py"))
slm = importlib.util.module_from_spec(sp); sys.modules["apex.engine.sl_x"] = slm; sp.loader.exec_module(slm)
def load(d):
    z = np.load(f"D:/ApexOptions/research/books25dec/px/{d}.npz"); return [str(x) for x in z["keys"]], np.round(z["a"][:, :, 0].astype(float), 2), z["age"], int(z["base"])
K, L, G, base = load(before); prior = {}
for i, k in enumerate(K):
    if "|OPT|" in k:
        l = np.where(G[i] <= 5, L[i], np.nan)[900:900 + 390 * 60]; prior[k] = {"hi": float(np.nanmax(l)), "lo": float(np.nanmin(l)), "close": float(l[np.isfinite(l)][-1])}
K, L, G, base = load(day); spot = L[K.index("NIFTY|SPOT")]
ks = [(i, k, float(k.split("|")[3]), k.split("|")[4]) for i, k in enumerate(K) if "|OPT|" in k]
LL = {i: L[i].tolist() for i, *_ in ks}; GG = {i: (G[i] <= 5).tolist() for i, *_ in ks}; S = spot.tolist()
sl = slm.StrikeLevels(day, prior); ev, after = [], []; n = 0
RESTART = 13833                                                   # 12:50:33, the engine's own line in the events file
writes = 0
for s in range(900, 900 + 390 * 60):
    if s == RESTART:
        old = sl; sl = slm.StrikeLevels(day, prior)
        if mode in ("keep", "rearm"): sl.load(pickle.loads(pickle.dumps(old.dump(), protocol=5)))
    hm = 540 + s // 60; clock = "%02d:%02d:%02d" % (9 + s // 3600, s % 3600 // 60, s % 60); a0 = len(ev)
    for i, k, strike, rr in ks:
        if not GG[i][s]: continue
        n += 1
        for e in sl.add(base + s + 0.7, k, LL[i][s], hm):
            if abs(strike - S[s]) <= 150:
                ev.append(dict(e, time=clock, strike=strike, rr=rr))
                if mode != "old": sl.follow(e)
    writes += len(ev) - a0 if mode == "old" else len(ev) > a0
    if mode != "old" and sl.after:
        A = sl.take_after(); after += [dict(a, time=clock) for a in A]; writes += 1
        if mode == "rearm":
            for a in A:
                if a["after"] == "came back":
                    x = a["id"].split("|"); sl.s["NIFTY|OPT|" + "|".join(x[:3])]["done"].pop((float(x[3]), x[4]), None)
with open(f"s17_{mode}.jsonl", "w", encoding="utf-8") as f: f.writelines(json.dumps(e) + "\n" for e in ev)
if mode != "old":
    with open(f"s17_{mode}_after.jsonl", "w", encoding="utf-8") as f: f.writelines(json.dumps(e) + "\n" for e in after)
pickle.dump((sl.dump_day(), {k: {a: b for a, b in sl.view(k).items() if a != "or_so_far"} for _, k, *_ in ks}), open(f"s17_{mode}_end.pkl", "wb"))
print(mode, "prices fed", n, "| records", len(ev), "| after-records", len(after), "| bytes", os.path.getsize(f"s17_{mode}.jsonl"), "+", os.path.getsize(f"s17_{mode}_after.jsonl") if mode != "old" else 0, "| times a file is opened and written", writes)
