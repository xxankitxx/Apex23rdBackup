"""calculus 12: the two finalists, judged and window, ONCE each (tuning finished on found; s01/s09/s11)."""
import sys; sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena
H = r"D:\ApexOptions\data\research\14nov\agents\calculus\\"
for name, gen in (("FINAL_mid_ignite", "gen_mid_ignite.py"), ("FINAL_d1_vel", "gen_d1_vel.py")):
    R = arena.evaluate(H + gen, name=name, splits=("judged", "window"), save=H + f"trades/final__{name}.parquet")
    arena.record("calculus", name, R, "finalist: judged + window evaluated once (s12_final.py)")
    arena.report(R)
    print(flush=True)
