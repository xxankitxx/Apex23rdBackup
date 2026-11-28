"""the ONE out-of-sample look at the two finalists (judged and window), after tuning on found was finished."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena, pandas as pd
D = r"D:\ApexOptions\data\research\14nov\agents\squeeze"
out = []
for nm in ("xfade", "xfade_top10"):
    R = arena.evaluate(rf"{D}\gen_{nm}.py", name=nm, splits=("judged", "window"), save=rf"{D}\trades_{nm}_judged_window.parquet")
    arena.record("squeeze", f"{nm}_judged_window", R, "final out-of-sample look, once")
    out.append(R)
R = pd.concat(out, ignore_index=True); arena.report(R); R.to_csv(rf"{D}\final_judged_window.csv", index=False)
