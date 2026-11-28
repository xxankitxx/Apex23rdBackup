import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\iv_dynamics")
import arena, ivconf, grid
N = ("normal",)
V = {"g2 cont ZT0.40 A0.10": (ivconf.make(ZT=0.40, A=0.10), N),
     "g2 cont ZT0.40 A0.10 from 12:15": (ivconf.make(ZT=0.40, A=0.10, first_min=180), N),
     "g2 cont ZT0.40 A0.10 hold10800": (ivconf.make(ZT=0.40, A=0.10, exits=dict(hold=10800)), N)}
R = grid.run(V, "found", note="grid 2: plateau centre, afternoon-only, longer hold")
arena.report(R)
R.to_csv(r"D:\ApexOptions\data\research\14nov\agents\iv_dynamics\grid2_found.csv", index=False)
