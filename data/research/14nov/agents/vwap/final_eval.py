"""The three finalists, fixed before this run, scored ONCE each on the judged and window splits with arena.evaluate."""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import pandas as pd, arena
F = ["gen_vband2.py", "gen_vband2_wide.py", "gen_vband2_wide_g15.py"]
out = []
for f in F:
    t = time.time()
    name = f[4:-3]
    R = arena.evaluate(os.path.join(HERE, f), name=name, splits=("judged", "window"), save=os.path.join(HERE, f"final_{name}_trades.parquet"))
    arena.record("vwap", "FINAL_" + name, R, note="finalist, judged+window, evaluated once")
    arena.report(R); print(f"{name} {time.time() - t:.0f}s", flush=True)
    out.append(R)
pd.concat(out).to_csv(os.path.join(HERE, "final_judged_window.csv"), index=False)
print("done")
