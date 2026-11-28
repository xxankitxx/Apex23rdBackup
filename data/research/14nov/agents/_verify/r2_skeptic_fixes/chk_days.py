import os, sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena, lab1s
for sp in ("found", "judged", "window"):
    days = arena.sessions(sp)
    norm = [d for d in days if d in lab1s.meta() and not arena.is_expiry(d) and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
    exp = [d for d in days if d in lab1s.meta() and arena.is_expiry(d)]
    wxn = [d for d in norm if arena.has_wx(d)]
    missfe = [d for d in days if arena.has_wx(d) and not os.path.exists(os.path.join(arena.FE, d + ".parquet"))]
    print(sp, len(days), "normal", len(norm), "normal_with_wx", len(wxn), "expiry", len(exp), "wx_but_no_feat", len(missfe), missfe[:5])
t = time.time(); c = arena.context(arena.sessions("judged")[3]); print("ctx s", round(time.time() - t, 2))
