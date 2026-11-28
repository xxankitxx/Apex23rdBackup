import sys, os
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\iv_dynamics")
import arena, pandas as pd
P = r"D:\ApexOptions\data\research\14nov\agents\iv_dynamics"
out = []
for f, nm in (("ivconf_f1.py", "F1 ivconf ZT.40 A.10"), ("ivconf_f2.py", "F2 ivconf ZT.40 A.10 from 12:15")):
    R = arena.evaluate(os.path.join(P, f), name=nm, splits=("window",), day_types=("normal",), save=os.path.join(P, "final_window_" + f.replace(".py", ".parquet")))
    arena.record("iv_dynamics", nm + " [WINDOW, final, with mfeat fallback]", R, "finalist, window split evaluated once after tuning ; the previous window run had M=None on 13 of 14 normal days (s44 skips recorded sessions), so this is the first real window test")
    out.append(R)
R = pd.concat(out); arena.report(R); R.to_csv(os.path.join(P, "final_window.csv"), index=False)
