import numpy as np, pandas as pd
exec(open("explore6.py").read().split("rows = []")[0])
rows = []
def gate(name, mask, thr=0.40):
    A["_g"] = np.where(mask, 1.0, -1.0)
    r = screen("z30", thr, "_g", 0.5, "cont")
    rows.append(dict(name=name, thr=thr, **(r or {})))
ivx = A.ivx15; vp = A.o_vol_pace
gate("control", np.ones(len(A), bool))
gate("ivx>=.1 (F1)", ivx >= 0.1)
for v in (1.3, 1.6, 2.0):
    gate(f"volpace>={v}", vp >= v)
    gate(f"ivx>=.1 OR volpace>={v}", (ivx >= 0.1) | (vp >= v))
    gate(f"ivx>=.1 AND volpace>={v}", (ivx >= 0.1) & (vp >= v))
gate("ivx>=.1 OR volpace>=1.6 thr.35", (ivx >= 0.1) | (vp >= 1.6), 0.35)
R = pd.DataFrame(rows); pd.set_option("display.width", 200); print(R.to_string())
