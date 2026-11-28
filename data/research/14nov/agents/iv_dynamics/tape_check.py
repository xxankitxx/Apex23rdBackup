"""robustness (not tuning): F1's window entries priced on the TAPE (real per-second quotes) vs real-IV, trade by trade."""
import sys
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\iv_dynamics")
import numpy as np, pandas as pd
from apex import fastlab as FL
import arena
T = pd.read_parquet(r"D:\ApexOptions\data\research\14nov\agents\iv_dynamics\final_window_ivconf_f1.parquet")
rows = []
for day, g in T.groupby("day"):
    if day not in arena.REC:
        continue
    F = FL.load_day(day)
    for t in g.itertuples():
        tp = FL.run(F, [(int(t.i_in) - 1, t.side, "x")])
        rows.append(dict(day=day, side=t.side, minute=t.minute, realiv=t.ret, tape=tp[0]["ret"] if tp else np.nan))
R = pd.DataFrame(rows); print(R.round(2).to_string())
ok = R.dropna()
print(f"n {len(ok)}  mean realiv {ok.realiv.mean():+.2f}  tape {ok.tape.mean():+.2f}  corr {np.corrcoef(ok.realiv, ok.tape)[0, 1]:.2f}  winners realiv {100 * (ok.realiv > 0).mean():.0f}% tape {100 * (ok.tape > 0).mean():.0f}%")
