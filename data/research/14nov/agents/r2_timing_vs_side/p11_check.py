"""equality check: the lean generators' sides/minutes == the screening table's (FOUND, 3 sessions)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, r"D:/ApexOptions/data/research/14nov/work")
import numpy as np, pandas as pd
import arena
A = pd.read_parquet(os.path.join(HERE, "screen_found.parquet"))
F = pd.read_parquet(os.path.join(HERE, "feat_found.parquet"))
import tvs_feat
g1 = arena.load_gen(os.path.join(HERE, "gen_tvs_er25_ivatm.py")); g3 = arena.load_gen(os.path.join(HERE, "gen_tvs_er25_fade20_normal.py"))
for d in ("2026-06-10", "2026-08-13", "2026-09-30"):
    ctx = arena.context(d)
    Ft = tvs_feat.derive(F[F.day == d].sort_values("i"))
    exp1 = [(int(r.i), "CE" if r.ivgap_atm_rel > 0 else "PE") for r in Ft.itertuples() if r.er20 >= 0.25 and np.isfinite(r.ivgap_atm_rel) and r.ivgap_atm_rel != 0]
    got1 = [(s[0], s[1]) for s in g1(ctx)]
    exp3 = [(int(r.i), "CE" if r.fade20 > 0 else "PE") for r in Ft.itertuples() if r.er20 >= 0.25 and r.fade20 != 0] if not ctx["D"]["dte0"] else []
    got3 = [(s[0], s[1]) for s in g3(ctx)]
    print(d, "F1", len(got1), got1 == exp1, "F3", len(got3), got3 == exp3)
