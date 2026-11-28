"""auditor a01: what data each split really has right now, and whether the champion cache matches it."""
import os, sys, glob
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import arena, lab1s

meta = lab1s.meta()
FE = arena.FE
rows = []
for sp in ("found", "judged", "window"):
    for d in arena.sessions(sp):
        m = meta.get(d)
        rows.append(dict(split=sp, day=d, inmeta=m is not None, expiry=bool(m and m["dte0"]), wx=arena.has_wx(d),
                         feat=os.path.exists(os.path.join(FE, d + ".parquet")), rec=d in arena.REC,
                         fut=os.path.exists(arena._fut_path(d))))
I = pd.DataFrame(rows)
print(I.groupby(["split", "expiry"])[["inmeta", "wx", "feat", "rec", "fut"]].sum().assign(n=I.groupby(["split", "expiry"]).size()))
C = arena.champion_trades()
C["wx_now"] = C.day.map(arena.has_wx)
print("\nchampion cache: trades by price mode and wx-now")
print(C.groupby(["price", "wx_now"]).size())
miss_exp = sorted(set(I[(I.expiry) & (I.wx)].day) - set(C.day))
print("\nexpiry days with wx now but no champion trade in the cache:", len(miss_exp), miss_exp[:40])
# days that the cache priced on the model but now have real-IV bars
stale = sorted(set(C[(C.price == "model") & (C.wx_now)].day))
print("normal days the cache priced on the model that now have real bars:", len(stale))
I.to_csv(os.path.join(os.path.dirname(__file__), "inventory.csv"), index=False)
# strikes downloaded per day: width around the open
for d in ["2026-06-02", "2026-08-12", "2026-10-07"]:
    wx = arena._wx(d)
    if wx is None:
        continue
    ks = sorted({int(x.split(":")[1]) for x in wx.what.unique() if x.startswith("opt:")})
    D = lab1s.session(d)
    fw = D["fwd"]
    print(d, "strikes", ks[0], "..", ks[-1], len(ks), "fwd open/min/max", round(np.nanmin(fw[:60]), 0), round(np.nanmin(fw), 0), round(np.nanmax(fw), 0),
          "what kinds", sorted({x.split(':')[0] for x in wx.what.unique()}))
