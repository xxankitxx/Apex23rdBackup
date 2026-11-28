import sys, os, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena
miss = []
for sp in ("found", "judged", "window"):
    ds = arena.sessions(sp)
    for d in ds:
        p = os.path.join(arena.FE, f"{d}.parquet")
        w = os.path.join(arena.WX, f"{d}.parquet")
        if not os.path.exists(p) and os.path.exists(w):
            miss.append((sp, d))
    print(sp, len(ds), "normal", sum(1 for d in ds if not arena.is_expiry(d)))
print("would-build feats:", miss)
t = time.time()
ctx = arena.context(arena.sessions("found")[3])
print("ctx secs", round(time.time() - t, 1))
import importlib.util
g = arena.load_gen(r"D:\ApexOptions\data\research\14nov\agents\reentry\gen_rx20.py")
t = time.time(); s = g(ctx); print("gen secs", round(time.time() - t, 1), s)
