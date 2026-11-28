"""sweep 1, FOUND split only: the theta-hurdle rule (fade and momentum), its threshold, window, delta-by-regime,
horizon-matched hold, and two references (the known 20- and 60-minute fades). Every variant recorded."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\greeks_select")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import sweep, lab1s
from gk import make


def ref(W, z):
    def f(ctx):
        return lab1s.sig_fade(ctx["D"], W, z)
    return f


V = {"ref_fade20_z06": ref(20, 0.6), "ref_fade60_z07": ref(60, 0.7)}
for mode in ("fade", "mom"):
    for g in (0.03, 0.05, 0.07, 0.10, 0.15, 0.20, 0.30):
        V[f"{mode}_W20_g{g:.2f}"] = make(mode=mode, W=20, g=g)
    for g in (0.05, 0.10, 0.20):
        V[f"{mode}_W60_g{g:.2f}"] = make(mode=mode, W=60, g=g)
    for g in (0.05, 0.15):
        V[f"{mode}_W20_g{g:.2f}_dtTheta"] = make(mode=mode, W=20, g=g, dtrule="theta")
V["fade_W20_g0.05_hold30"] = make(mode="fade", W=20, g=0.05, exits=dict(hold=1800))
V["mom_W20_g0.10_nogamma"] = make(mode="mom", W=20, g=0.10, gamma=False)
V["fade_W20_g0.05_modelIV"] = make(mode="fade", W=20, g=0.05, use_real=False)

if __name__ == "__main__":
    out = sweep.evaluate_many(V, split="found", note="sweep1 found",
                              save_trades=r"D:\ApexOptions\data\research\14nov\agents\greeks_select\sweep1_found_trades.parquet")
    R = sweep.show(out)
    R.to_csv(r"D:\ApexOptions\data\research\14nov\agents\greeks_select\sweep1_found.csv", index=False)
