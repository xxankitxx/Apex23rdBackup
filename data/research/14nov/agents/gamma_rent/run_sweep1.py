"""sweep 1 on FOUND only: the theme as written (rent + trend), its mirror images, and the rent ratio as a gate on the
known stretched-move fade. Every variant recorded."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\gamma_rent")
import pandas as pd
import sweep
from gr_gen import make

import numpy as np, arena
from gr_gen import rv_minutes
_A = pd.read_parquet("D:/ApexOptions/data/research/14nov/agents/gamma_rent/table_found.parquet")
_d = _A.day.iloc[0]; _c = arena.context(_d); _rv = rv_minutes(_c["D"], 15)
_t = _A[_A.day == _d]
print("sanity rv15 max abs diff vs table (minutes 10+):", float(np.nanmax(np.abs(_rv[_t.m.to_numpy()][5:] - _t.rv15.to_numpy()[5:]))), flush=True)
V = {
    "rent_trend_m15": make(N=15, thr=1.0, iv="model", dirn="trend", L=15),
    "rent_trend_r15": make(N=15, thr=1.0, iv="real", dirn="trend", L=15),
    "rent_trend_m30_L30": make(N=30, thr=1.0, iv="model", dirn="trend", L=30),
    "rent_trend_m15_volx": make(N=15, thr=1.0, iv="model", dirn="trend", L=15, volx=(1.5, 0.25)),
    "rent_fade_m15": make(N=15, thr=1.0, iv="model", dirn="fade", L=15),
    "quiet_fade60_m15": make(N=15, rho_max=0.7, iv="model", dirn="fade", L=60, gap=1200),
    "fade60_all": make(N=15, thr=0.0, iv="model", dirn="fade", L=60, z=0.7, gap=3600),
    "fade60_rent_r": make(N=15, thr=1.0, iv="real", dirn="fade", L=60, z=0.7, gap=3600),
    "fade60_rent_m": make(N=15, thr=1.0, iv="model", dirn="fade", L=60, z=0.7, gap=3600),
    "fade20_all": make(N=15, thr=0.0, iv="model", dirn="fade", L=20, z=0.6, gap=1200),
    "fade20_rent_r": make(N=15, thr=1.0, iv="real", dirn="fade", L=20, z=0.6, gap=1200),
    "fade20_rent_m": make(N=15, thr=1.0, iv="model", dirn="fade", L=20, z=0.6, gap=1200),
    "fade20_rent_r_state": make(N=15, thr=1.0, iv="real", dirn="fade", L=20, z=0.6, gap=0),
    "exp_trend_m30": make(N=30, thr=1.0, iv="model", dirn="trend", L=30, days="expiry"),
}
out = sweep.evaluate_many(V, split="found", note="sweep1 found", save_trades=r"D:\ApexOptions\data\research\14nov\agents\gamma_rent\sweep1_found_trades.parquet")
R = sweep.show(out)
R.to_csv(r"D:\ApexOptions\data\research\14nov\agents\gamma_rent\sweep1_found.csv", index=False)
