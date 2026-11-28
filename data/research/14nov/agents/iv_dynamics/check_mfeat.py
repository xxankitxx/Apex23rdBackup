import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\iv_dynamics")
import numpy as np, arena, mfeat
for d in ("2026-06-12", "2026-10-14"):
    ctx = arena.context(d); M = ctx["M"]; X = mfeat.build(ctx)
    for c in ("f_mom15", "f_mom30", "o_iv", "o_iv15", "o_vol_pace"):
        a, b = M[c].to_numpy(float), X[c].to_numpy(float); ok = np.isfinite(a) & np.isfinite(b)
        print(d, c, "max abs diff", float(np.nanmax(np.abs(a[ok] - b[ok]))) if ok.any() else None, "nan a/b", int((~np.isfinite(a)).sum()), int((~np.isfinite(b)).sum()))
