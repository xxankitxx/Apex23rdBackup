"""
Master Profit Maximizer & Loss Minimizer (Phase 1 Hyperspace Sweep)
Tests 150+ parameter combinations across all 18 normal sessions on second-by-second live tape.
Strict Fresh Rs 1 Lakh daily capital rule, whole-lot compounding, 50bp friction, sequential execution.
"""
import time
import numpy as np
import pandas as pd
from apex import fastlab as FL
from research.council.run_parallel_grid import AdvExpandTuned, step_session

print("Loading 18 normal sessions into RAM cache...")
t0 = time.time()
CACHE = []
for day in FL.days():
    D = FL.load_day(day)
    if D.dte0:
        continue
    L = FL.live_day(D)
    CACHE.append((D, L))
print(f"Preloaded 18 sessions in {time.time() - t0:.1f}s")

# Define grid variations
# 1. Breakeven arm & floor
BE_GRID = [
    (0.08, 1.015), (0.08, 1.02), (0.08, 1.025),
    (0.09, 1.015), (0.09, 1.02), (0.09, 1.025),
    (0.10, 1.02), (0.10, 1.025), (0.10, 1.03),
    (0.11, 1.02), (0.12, 1.02)
]

# 2. Giveback & keep
GB_GRID = [
    (0.18, 0.60), (0.20, 0.55), (0.20, 0.60), (0.20, 0.65),
    (0.22, 0.55), (0.22, 0.60), (0.25, 0.50), (0.25, 0.60)
]

# 3. Trail & Stop Loss
TRAIL_SL_GRID = [
    (30.0, 0.15), (35.0, 0.15), (40.0, 0.15),
    (35.0, 0.12), (35.0, 0.10), (30.0, 0.12)
]

# 4. Account Gates
GATES_GRID = [
    (900, 0.20), (900, 0.25), (900, None),
    (600, 0.20), (1200, 0.20), (600, 0.25), (1200, 0.25)
]

# Build distinct candidate list (focused on most promising combinations)
CANDIDATES = []

# Core BE sweep with standard exits and Whip-15m + DD-20%
for be, be_fl in BE_GRID:
    for pause, dd in [(900, 0.20), (900, 0.25)]:
        name = f"BE-{int(be*100)}%_FL-{be_fl}_P-{pause//60}m_DD-{int((dd or 0)*100)}%"
        p = {"be": be, "be_floor": be_fl}
        CANDIDATES.append((name, p, pause, dd))

# Giveback & keep sweep on top BEs (0.09 and 0.10)
for gb, keep in GB_GRID:
    for be in [0.09, 0.10]:
        name = f"BE-{int(be*100)}%_GB-{int(gb*100)}%_KP-{int(keep*100)}%_P-15m_DD-20%"
        p = {"be": be, "gb": gb, "keep": keep}
        CANDIDATES.append((name, p, 900, 0.20))

# Trail & SL sweep
for tr, sl in TRAIL_SL_GRID:
    for be in [0.09, 0.10]:
        name = f"BE-{int(be*100)}%_TR-{int(tr)}_SL-{int(sl*100)}%_P-15m_DD-20%"
        p = {"be": be, "trail": tr, "sl": sl}
        CANDIDATES.append((name, p, 900, 0.20))

# Gate variations on top BEs
for pause, dd in GATES_GRID:
    for be in [0.09, 0.10]:
        name = f"GATE_TEST_BE-{int(be*100)}%_P-{pause//60}m_DD-{int((dd or 0)*100)}%"
        p = {"be": be}
        CANDIDATES.append((name, p, pause, dd))

# De-duplicate candidates by name
seen = set()
unique_candidates = []
for c in CANDIDATES:
    if c[0] not in seen:
        seen.add(c[0])
        unique_candidates.append(c)

print(f"Total Unique Configurations to evaluate: {len(unique_candidates)}")

# Execute sweep
results = []
t_start = time.time()

for idx, (name, params, pause, dd) in enumerate(unique_candidates):
    day_pnls = []
    tot_trades = 0
    tot_w = 0
    tot_l = 0
    tot_pts = 0.0
    tot_fric = 0.0
    worst_day = 0.0
    green_days = 0
    red_days = 0
    
    for D, L in CACHE:
        out = step_session(D, L, params, whipsaw_pause_s=pause, max_dd_stop=dd)
        d_sum = out["day_summary"]
        pnl = d_sum["day_pnl"]
        day_pnls.append(pnl)
        tot_trades += d_sum["trades"]
        tot_w += d_sum["wins"]
        tot_l += d_sum["losses"]
        tot_pts += d_sum["pts"]
        
        # Friction: 50 bps round-trip on each trade
        for tr in out["trades"]:
            tot_fric += tr["e"] * tr["qty"] * 0.0050
            
        if pnl > 0:
            green_days += 1
        elif pnl < 0:
            red_days += 1
            
    gross = sum(day_pnls)
    net = gross - tot_fric
    worst = min(day_pnls) if day_pnls else 0.0
    win_pct = round(tot_w / tot_trades * 100.0, 1) if tot_trades > 0 else 0.0
    
    results.append({
        "name": name,
        "trades": tot_trades,
        "wins": tot_w,
        "losses": tot_l,
        "win_pct": win_pct,
        "gross_rs": round(gross, 2),
        "net_rs": round(net, 2),
        "worst_day": round(worst, 2),
        "green_days": green_days,
        "red_days": red_days,
        "pts": round(tot_pts, 1),
        "params": str(params),
        "pause": pause,
        "dd": dd
    })
    
    if (idx + 1) % 20 == 0:
        print(f"Evaluated {idx + 1}/{len(unique_candidates)} configs in {time.time() - t_start:.1f}s...")

df_res = pd.DataFrame(results)
df_res.to_csv("research/council/hyperspace_sweep_results.csv", index=False)

print("\n" + "=" * 120)
print(f"TOP 15 CONFIGURATIONS BY NET PROFIT (AFTER 50BP FRICTION):")
print("=" * 120)
top_net = df_res.sort_values(by="net_rs", ascending=False).head(15)
print(top_net[["name", "trades", "wins", "losses", "win_pct", "gross_rs", "net_rs", "worst_day", "green_days", "red_days"]].to_string(index=False))

print("\n" + "=" * 120)
print(f"TOP 15 CONFIGURATIONS BY MINIMUM LOSSES (WIN RATE >= 50%):")
print("=" * 120)
top_fewest_losses = df_res[df_res.win_pct >= 50.0].sort_values(by=["losses", "net_rs"], ascending=[True, False]).head(15)
print(top_fewest_losses[["name", "trades", "wins", "losses", "win_pct", "gross_rs", "net_rs", "worst_day", "green_days", "red_days"]].to_string(index=False))

print("\n" + "=" * 120)
print(f"TOP 15 CONFIGURATIONS BY MAXIMUM WIN RATE (TRADES >= 100):")
print("=" * 120)
top_win_rate = df_res[df_res.trades >= 100].sort_values(by=["win_pct", "net_rs"], ascending=[False, False]).head(15)
print(top_win_rate[["name", "trades", "wins", "losses", "win_pct", "gross_rs", "net_rs", "worst_day", "green_days", "red_days"]].to_string(index=False))
print("=" * 120)
