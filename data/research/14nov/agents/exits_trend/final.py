"""exits_trend: the finalists, evaluated ONCE on found + judged + window (normal days), plus the champion's normal leg
re-priced on today's data as the like-for-like reference (the cached _champion_trades.parquet predates part of the
minute-history download)."""
import sys, os
sys.path.insert(0, r'D:\ApexOptions\data\research\14nov\work')
import pandas as pd, arena
H = os.path.dirname(os.path.abspath(__file__))
todo = [("F1_brk_pm300w", os.path.join(H, "gen_brk_pm300w.py")),
        ("F2_pb_t900w", os.path.join(H, "gen_pb_t900w.py")),
        ("REF_champion_normal", r"D:\ApexOptions\data\research\14nov\work\gen_champion.py")]
out = []
for name, p in todo:
    R = arena.evaluate(p, name=name, splits=("found", "judged", "window"), day_types=("normal",), save=os.path.join(H, f"final_{name}.parquet"))
    arena.record("exits_trend", name, R, note="final: evaluated once on found+judged+window, normal days" + (" (reference, not a finalist)" if name.startswith("REF") else ""))
    arena.report(R); out.append(R); print(flush=True)
pd.concat(out).to_csv(os.path.join(H, "final.csv"), index=False)
