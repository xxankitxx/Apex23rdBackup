"""levels 04: causality check of lv_gen: signals at or before a cut row must not change when every row after the cut
is replaced by the cut row's value (no information from later in the day). A few found sessions, every batch1 variant."""
import os, sys, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np
import arena, lv_gen
from lv_batches import BATCHES
V = BATCHES[sys.argv[1] if len(sys.argv) > 1 else "batch1"]
days = arena.sessions("found")
bad = 0; nsig = 0
t0 = time.time()
for d in days[3::25]:
    ctx = arena.context(d)
    for n, p in V.items():
        g = lv_gen.make(p)
        full = g(ctx)
        nsig += len(full)
        for c in (3000, 9000, 15000):
            fs = ctx["D"]["fs"].copy(); fs[c + 1:] = fs[c]
            D2 = dict(ctx["D"]); D2["fs"] = fs
            cut = g(dict(ctx, D=D2))
            a = [s[:2] for s in full if s[0] <= c]; b = [s[:2] for s in cut if s[0] <= c]
            if a != b:
                bad += 1; print("MISMATCH", d, n, c, a[-3:], b[-3:])
print("days checked", len(days[3::25]), "signals", nsig, "mismatches", bad, f"{time.time() - t0:.0f} s")
