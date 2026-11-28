"""sweep 2 on FOUND only: is the rent-gated 60-minute fade a plateau or a spike; do vol-scaled exits hold on expiry."""
import sys
sys.path.insert(0, "D:/ApexOptions/data/research/14nov/agents/gamma_rent")
import sweep
from gr_gen import make

V = {
    "s2_fade60_rent_r_t09": make(N=15, thr=0.9, iv="real", dirn="fade", L=60, z=0.7, gap=3600),
    "s2_fade60_rent_r_t11": make(N=15, thr=1.1, iv="real", dirn="fade", L=60, z=0.7, gap=3600),
    "s2_fade60_rent_r_z06": make(N=15, thr=1.0, iv="real", dirn="fade", L=60, z=0.6, gap=3600),
    "s2_fade60_rent_r_z08": make(N=15, thr=1.0, iv="real", dirn="fade", L=60, z=0.8, gap=3600),
    "s2_fade60_rent_r_N30": make(N=30, thr=1.0, iv="real", dirn="fade", L=60, z=0.7, gap=3600),
    "s2_fade60_rent_r_N10": make(N=10, thr=1.0, iv="real", dirn="fade", L=60, z=0.7, gap=3600),
    "s2_fade45_rent_r": make(N=15, thr=1.0, iv="real", dirn="fade", L=45, z=0.65, gap=2700),
    "s2_fade60_rent_m_t12": make(N=15, thr=1.2, iv="model", dirn="fade", L=60, z=0.7, gap=3600),
    "s2_rent_trend_volx_c1": make(N=15, thr=1.0, iv="model", dirn="trend", L=15, volx=(1.0, 0.25)),
    "s2_rent_trend_volx_c2": make(N=15, thr=1.0, iv="model", dirn="trend", L=15, volx=(2.0, 0.30)),
    "s2_fade60_rent_r_volx": make(N=15, thr=1.0, iv="real", dirn="fade", L=60, z=0.7, gap=3600, volx=(1.5, 0.25)),
}
out = sweep.evaluate_many(V, split="found", note="sweep2 found", save_trades="D:/ApexOptions/data/research/14nov/agents/gamma_rent/sweep2_found_trades.parquet")
R = sweep.show(out)
R.to_csv("D:/ApexOptions/data/research/14nov/agents/gamma_rent/sweep2_found.csv", index=False)
