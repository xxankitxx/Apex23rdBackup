import os, sys, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, fb_lib
days = arena.sessions("found")[::12]
t0 = time.time(); E = []
for d in days:
    ctx = arena.context(d)
    if ctx is None: continue
    t1 = time.time()
    ev = fb_lib.raw_events(ctx)
    for e in ev: e["day"] = d
    E += ev
    print(d, len(ev), f"{time.time()-t1:.2f}s")
E = pd.DataFrame(E)
print(E.groupby(["fam", "c"]).size().unstack())
print(E[["P", "ttf", "age", "depth", "minute"]].describe().round(1))
print(len(E.drop_duplicates(["day", "k", "side"])), "unique entries;", f"{time.time()-t0:.0f}s")
