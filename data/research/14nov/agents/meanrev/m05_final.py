"""meanrev 05: the three finalists, ONCE each, through arena.evaluate (judged and window; the first also on found, to
check that m03_scan's single pass reproduces arena.evaluate exactly). Every result recorded."""
import os, sys
os.environ.setdefault("OMP_NUM_THREADS", "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import pandas as pd
import arena
F = [("gen_mr_union.py", ("found", "judged", "window")), ("gen_mr_reentry.py", ("judged", "window")), ("gen_mr_exhaust.py", ("judged", "window"))]
out = []
for f, sp in F:
    p = os.path.join(HERE, f)
    R = arena.evaluate(p, name=f[:-3], splits=sp, save=os.path.join(HERE, "trades", "final_" + f[:-3] + ".parquet"))
    arena.record("meanrev", "FINAL_" + f[:-3], R, note="finalist, judged/window evaluated once")
    arena.report(R); print(flush=True)
    out.append(R)
pd.concat(out, ignore_index=True).to_csv(os.path.join(HERE, "final.csv"), index=False)
print("DONE")
