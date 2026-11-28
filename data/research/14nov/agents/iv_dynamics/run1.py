import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\iv_dynamics")
import arena, ivconf
t0 = time.time()
g = ivconf.make(ZT=0.35, A=0.10, days=("normal", "expiry"))
R = arena.evaluate(g, name="ivconf z30>=.35 ivx15>=.10", splits=("found",), save=r"D:\ApexOptions\data\research\14nov\agents\iv_dynamics\t_v1.parquet")
arena.record("iv_dynamics", "v1 ivconf ZT.35 A.10 cool30 normal+expiry", R, "IV-confirmed continuation, default ladders")
arena.report(R); print("secs", round(time.time() - t0))
