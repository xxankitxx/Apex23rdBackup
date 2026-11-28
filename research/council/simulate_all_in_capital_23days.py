"""
Simulate TRUE ALL-IN CAPITAL COMPOUNDING across all 23 sessions (Oct 19 - Nov 20, 2026):
- Start Capital: Rs 100,000 (1 Lakh).
- Every trade: all-in with all capital: lots = math.floor(capital / (entry_price * 65)), qty = lots * 65.
- PnL = (exit - entry) * qty.
- Capital compounds trade-by-trade across the entire month.
- Covers ALL 23 sessions: 5 Expiry Sessions (c20_9y) + 18 Normal Sessions (adv_expand + ensemble with R-032).
"""
import os, sys
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path: sys.path.insert(0, _ROOT)

import pandas as pd
import numpy as np
from apex import fastlab as FL
from apex import config

days = FL.days()
print(f"Running ALL-IN capital compounding across all {len(days)} trading sessions...")

# 1. Load Expiry Days trades from fastlab play c20_9y
# 2. Load Normal Days trades from adv_expand and filtered baseline
# Let's collect all trade sequences day by day

START_CAPITAL = 100000.0 # Rs 1 Lakh
capital = START_CAPITAL

# Preload all trades for each day
all_day_trades = {}

# Expiry days
expiry_days = ['2026-10-19', '2026-10-27', '2026-11-03', '2026-11-09', '2026-11-17']
for d in expiry_days:
    D = FL.load_day(d)
    L = FL.live_day(D)
    tr = FL.play(D, L, 'c20_9y')
    # Sort by i_in
    tr_sorted = sorted(tr, key=lambda x: x['i_in'])
    all_day_trades[d] = tr_sorted

# Normal days
# On normal days, we have trades from adv_expand and the filtered baseline
df_adv = pd.read_csv("research/council/adv_expand_all_trades.csv")
# Also load baseline paper trades
non_expiry_days = [d for d in days if d not in expiry_days]

episodes = pd.read_csv("research/council/unified_atm_expansion_episodes.csv")
def to_sec(t_str):
    parts = [int(p) for p in str(t_str).split(':')]
    h, m = parts[0], parts[1]
    s = parts[2] if len(parts) > 2 else 0
    return (h - 9) * 3600 + (m - 15) * 60 + s

all_base = []
for d in non_expiry_days:
    f = f"data/paper/trades_{d}.csv"
    if os.path.exists(f):
        tdf = pd.read_csv(f)
        tdf['day'] = d
        all_base.append(tdf)
df_base = pd.concat(all_base, ignore_index=True)
df_base['t_in_s'] = df_base['time_in'].apply(to_sec)
df_base['t_out_s'] = df_base['time_out'].apply(to_sec)

# Flag trapped trades
trapped_indices = set()
for _, ep in episodes.iterrows():
    day = ep['day']
    side = ep['side']
    opp_side = 'PE' if side == 'CE' else 'CE'
    t0 = ep['t_start_s']
    t_peak = ep['t_peak_s']
    opp_trades = df_base[(df_base['day'] == day) & (df_base['rr'] == opp_side)]
    matches = opp_trades[(opp_trades['t_in_s'] >= t0 - 180) & (opp_trades['t_in_s'] <= t_peak)]
    for idx in matches.index:
        trapped_indices.add(idx)

df_base['is_trapped'] = False
df_base.loc[list(trapped_indices), 'is_trapped'] = True
df_base_filtered = df_base[~df_base['is_trapped']]

for d in non_expiry_days:
    # Combine adv_expand trades and filtered baseline trades for this day
    adv_d = df_adv[df_adv['day'] == d]
    base_d = df_base_filtered[df_base_filtered['day'] == d]
    
    combined_tr = []
    for _, r in adv_d.iterrows():
        combined_tr.append({
            'i_in': int(r['i_in']),
            'e': float(r['e']),
            'x': float(r['x']),
            'side': r['side'],
            'K': float(r['K']),
            'ret': float(r['ret']),
            'tag': r['why'],
            'src': 'adv_expand'
        })
    for _, r in base_d.iterrows():
        combined_tr.append({
            'i_in': int(r['t_in_s']),
            'e': float(r['entry']),
            'x': float(r['exit']),
            'side': r['rr'],
            'K': float(r['strike']),
            'ret': float(r['ret_pct']),
            'tag': r['why'],
            'src': 'baseline_filtered'
        })
    combined_tr.sort(key=lambda x: x['i_in'])
    all_day_trades[d] = combined_tr

# Now simulate true all-in compounding
daily_results = []
all_sim_trades = []

for d in days:
    D = FL.load_day(d)
    is_exp = D.dte0
    wday = pd.to_datetime(d).day_name()[:3]
    day_start_cap = capital
    day_trades = all_day_trades.get(d, [])
    
    n_taken = 0
    wins = 0
    losses = 0
    day_pts = 0.0
    lots_taken_list = []
    
    for t in day_trades:
        px = float(t['e'])
        if px <= 0: continue
        lots = int(capital // (px * config.LOT_SIZE))
        if lots < 1:
            continue # unaffordable
        qty = lots * config.LOT_SIZE
        exit_px = float(t['x'])
        pts_gain = exit_px - px
        pnl = round(pts_gain * qty, 2)
        capital = round(capital + pnl, 2)
        
        n_taken += 1
        lots_taken_list.append(lots)
        day_pts += pts_gain
        if pnl > 0:
            wins += 1
        elif pnl < 0:
            losses += 1
            
        all_sim_trades.append({
            'day': d,
            'type': 'EXPIRY' if is_exp else 'NORMAL',
            'side': t['side'],
            'strike': t['K'],
            'entry': px,
            'exit': exit_px,
            'pts': pts_gain,
            'lots': lots,
            'qty': qty,
            'pnl_rs': pnl,
            'ret_pct': t['ret'],
            'capital_after': capital,
        })
        
    day_pnl_rs = capital - day_start_cap
    day_ret_pct = (day_pnl_rs / day_start_cap) * 100.0 if day_start_cap > 0 else 0.0
    cum_ret_pct = (capital / START_CAPITAL - 1.0) * 100.0
    min_lots = min(lots_taken_list) if lots_taken_list else 0
    max_lots = max(lots_taken_list) if lots_taken_list else 0
    avg_lots = int(np.mean(lots_taken_list)) if lots_taken_list else 0
    
    daily_results.append({
        'day': d,
        'weekday': wday,
        'type': 'EXPIRY' if is_exp else 'NORMAL',
        'start_cap': day_start_cap,
        'trades': n_taken,
        'wins': wins,
        'losses': losses,
        'win_rate': (wins / n_taken * 100.0) if n_taken > 0 else 0.0,
        'day_pts': day_pts,
        'lots_range': f"{min_lots}-{max_lots}" if n_taken > 0 else "0",
        'avg_lots': avg_lots,
        'end_cap': capital,
        'pnl_rs': day_pnl_rs,
        'ret_pct': day_ret_pct,
        'cum_ret_pct': cum_ret_pct,
    })

df_daily = pd.DataFrame(daily_results)
df_daily.to_csv("research/council/all_in_compounding_daily.csv", index=False)
df_all_trades_sim = pd.DataFrame(all_sim_trades)
df_all_trades_sim.to_csv("research/council/all_in_compounding_trades.csv", index=False)

print("\n" + "="*135)
print(f"{'Date':10s} {'Day':4s} {'Type':7s} | {'Start Cap (Rs)':15s} | {'Tr':3s} {'W':2s} {'L':2s} {'Lots Range':10s} | {'Pts PnL':9s} | {'Day PnL (Rs)':15s} | {'End Cap (Rs)':15s} | {'Day %':7s} | {'Cum %':8s}")
print("="*135)
for _, r in df_daily.iterrows():
    print(f"{r['day']:10s} {r['weekday']:4s} {r['type']:7s} | Rs {r['start_cap']:12,.2f} | {r['trades']:2d} {r['wins']:2d} {r['losses']:2d} {r['lots_range']:10s} | {r['day_pts']:+7.2f}pt | Rs {r['pnl_rs']:+12,.2f} | Rs {r['end_cap']:12,.2f} | {r['ret_pct']:+6.1f}% | {r['cum_ret_pct']:+7.1f}%")
print("="*135)
tot_trades = df_daily['trades'].sum()
tot_wins = df_daily['wins'].sum()
tot_losses = df_daily['losses'].sum()
tot_pnl_rs = capital - START_CAPITAL
tot_cum_ret = (capital / START_CAPITAL - 1.0) * 100.0
win_days = (df_daily['pnl_rs'] > 0).sum()

print(f"START CAPITAL: Rs {START_CAPITAL:,.2f}")
print(f"FINAL CAPITAL: Rs {capital:,.2f} ({tot_cum_ret:+.1f}% Total Growth)")
print(f"TOTAL NET PROFIT: Rs {tot_pnl_rs:+,.2f}")
print(f"Total Trades: {tot_trades} | Wins: {tot_wins} | Losses: {tot_losses} | Win Rate: {tot_wins/tot_trades*100:.1f}%")
print(f"Profitable Sessions: {win_days} / {len(df_daily)} ({win_days/len(df_daily)*100:.1f}% Win Days)")
print("="*135)
