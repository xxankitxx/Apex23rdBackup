import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\iv_dynamics")
import arena, ivconf, grid
N = ("normal",)
V = {"g3 demand ZT0.35 A0.10 OR VP1.6": (ivconf.make(ZT=0.35, A=0.10, VP=1.6), N),
     "g3 demand ZT0.40 A0.10 OR VP1.6": (ivconf.make(ZT=0.40, A=0.10, VP=1.6), N),
     "g3 demand ZT0.40 A0.10 OR VP1.3": (ivconf.make(ZT=0.40, A=0.10, VP=1.3), N)}
R = grid.run(V, "found", note="grid 3: option-demand confirmation (IV bid OR option volume pace)")
arena.report(R)
R.to_csv(r"D:\ApexOptions\data\research\14nov\agents\iv_dynamics\grid3_found.csv", index=False)
