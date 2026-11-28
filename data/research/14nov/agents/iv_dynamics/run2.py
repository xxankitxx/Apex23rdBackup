import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\iv_dynamics")
import arena, ivconf, gens, grid
N = ("normal",); E = ("expiry",)
V = {}
for ZT in (0.30, 0.35, 0.45, 0.55):
    for A in (0.05, 0.10, 0.20):
        V[f"g1 cont ZT{ZT} A{A}"] = (ivconf.make(ZT=ZT, A=A), N)
V["g1 cont ZT0.35 noIV (control)"] = (ivconf.make(ZT=0.35, A=-99.0), N)
V["g1 cont ZT0.35 ivx5 A0.10"] = (None, N)
import numpy as np
def _iv5(ctx, base=ivconf.make(ZT=0.35, A=0.10, ivcol="o_iv5", momcol="f_mom5")):
    b0, b1 = ivconf.B0, ivconf.B1
    ivconf.B0, ivconf.B1 = gens.B5
    try:
        return base(ctx)
    finally:
        ivconf.B0, ivconf.B1 = b0, b1
V["g1 cont ZT0.35 ivx5 A0.10"] = (_iv5, N)
V["g1 skewconf ZT0.35 S0.15"] = (gens.skewconf(0.35, 0.15), N)
V["g1 skewconf+iv ZT0.35 S0.10 A0.05"] = (gens.skewconf(0.35, 0.10, need_iv=0.05), N)
V["g1 fade20 0.6 (control)"] = (gens.fade_iv(), N)
V["g1 fade20 0.6 calm ivx<0"] = (gens.fade_iv(iv_rule="calm", A=0.0), N)
V["g1 fade20 0.6 hot ivx>=0"] = (gens.fade_iv(iv_rule="hot", A=0.0), N)
V["g1 exp notrich ZT0.30"] = (gens.exp_notrich(0.30), E)
R = grid.run(V, "found", note="grid 1: IV-confirmed continuation plateau, controls, skew, fade with IV")
arena.report(R)
R.to_csv(r"D:\ApexOptions\data\research\14nov\agents\iv_dynamics\grid1_found.csv", index=False)
