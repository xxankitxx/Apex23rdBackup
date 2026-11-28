import sys, os
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\iv_dynamics")
import numpy as np, pandas as pd, arena, ivconf
rows = []
for sp in ("window",):
    for d in arena.sessions(sp):
        if arena.is_expiry(d):
            continue
        M = arena._minute_feats(d)
        m = arena.lab1s.meta().get(d, {})
        if M is None:
            rows.append(dict(day=d, M=False)); continue
        em = m.get("em"); z = M.f_mom30 / em; ivx = M.o_iv15 - (ivconf.B0 + ivconf.B1 * M.f_mom15)
        ok = (M.minute >= 20) & (M.minute <= 330)
        rows.append(dict(day=d, M=True, em=round(em, 1), iv=round(M.o_iv.median(), 2), n_z40=int(((z.abs() >= 0.4) & ok).sum()), n_both=int(((z.abs() >= 0.4) & (ivx >= 0.1) & ok).sum()),
                         ivx_nan=int(ivx.isna().sum()), dayrng=round(M.f_dayrng.iloc[-1], 0)))
print(pd.DataFrame(rows).to_string())
