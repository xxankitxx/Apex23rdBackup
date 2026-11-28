"""s07: within-day shuffle test (lab.veto_test) of each within-day scenario on each distinct spot book's OWN trades.
'keep scenario X' is tested as a veto of everything outside X: p = share of random same-size-per-day blocks that remove
at least as much loss. Day-level scenarios (expiry, vix) cannot be tested this way (the shuffle is inside a day)."""
import sys; sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); import lab
import pandas as pd, numpy as np
BOOKS = ["spot_dc12_t12", "spot_dc12_t12_1130", "spot_dc12_t12_first", "spot_ft_prem10", "spot_pb45", "spot_dual", "spot_dual_lvl", "spot_orb45"]
def sodt(r):
    t = r["trigger_t"] if pd.notna(r["trigger_t"]) else r["t_in"]
    return (t + 19800) % 86400
KEEP = {   # scenario kept -> mask = True to BLOCK
    "keep morning": lambda r: not (sodt(r) < 11.5 * 3600),
    "keep midday": lambda r: not (11.5 * 3600 <= sodt(r) < 13.5 * 3600),
    "keep afternoon": lambda r: not (sodt(r) >= 13.5 * 3600),
    "keep er_day>=.10": lambda r: not (r["w_er_day"] >= 0.10) if pd.notna(r["w_er_day"]) else True,
    "keep er_day<.10": lambda r: not (r["w_er_day"] < 0.10) if pd.notna(r["w_er_day"]) else True,
    "keep reg DIR/BRK": lambda r: r["w_regime"] not in ("DIRECTIONAL", "BREAKOUT"),
    "keep reg RNG/COMP": lambda r: r["w_regime"] not in ("RANGE", "COMPRESSION"),
    "drop reg UNC/EXH/WARM": lambda r: r["w_regime"] in ("UNCERTAIN", "EXHAUSTION", "WARMING"),
    "keep regime_with": lambda r: not (r["w_regime_with"] is True or r["w_regime_with"] == True) if pd.notna(r["w_regime_with"]) else True,
    "keep rv_ratio<1": lambda r: not (r["w_rv_ratio"] < 1.0) if pd.notna(r["w_rv_ratio"]) else True,
    "keep rv_ratio>=1": lambda r: not (r["w_rv_ratio"] >= 1.0) if pd.notna(r["w_rv_ratio"]) else True,
}
rows = []
for b in BOOKS:
    print(f"\n== {b}")
    for name, f in KEEP.items():
        o = lab.veto_test(f, books=[b], n_perm=3000, show=False)
        rows.append(dict(book=b, scen=name, **{k: v for k, v in o.items() if k not in ("books", "blocked_by_day")}))
        print(f"  {name:24s} blocks {o['blocked']:3d}/{o['trades']:3d} (L {o['blocked_losers']:3d} W {o['blocked_winners']:3d}) blocked sum {o['blocked_sum_ret']:+7.1f} "
              f"mean {o['blocked_mean_ret']}  kept mean {o['kept_mean_ret']} (all {o['all_mean_ret']}) kept win {o['kept_win_rate']} (all {o['all_win_rate']}) "
              f"days {o['days_with_a_block']:2d}  p {o['p_shuffle']:.3f}", flush=True)
pd.DataFrame(rows).to_csv("s07_veto_own.csv", index=False)
print("tests:", len(rows), " p<=0.05:", sum(r["p_shuffle"] <= 0.05 for r in rows))
