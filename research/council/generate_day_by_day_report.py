"""
Generate comprehensive day-by-day report across all 18 non-expiry sessions:
- Episodes & maximum moves
- Baseline live book performance
- Trapped trades filtered out
- adv_expand performance
- Combined Net Day Performance & Net Improvement
"""
import os, sys
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import glob
import pandas as pd
import numpy as np
from apex import fastlab as FL

all_days = FL.days()
non_expiry_days = [d for d in all_days if not FL.load_day(d).dte0]

episodes = pd.read_csv("research/council/unified_atm_expansion_episodes.csv")

def to_sec(t_str):
    parts = [int(p) for p in str(t_str).split(':')]
    h, m = parts[0], parts[1]
    s = parts[2] if len(parts) > 2 else 0
    return (h - 9) * 3600 + (m - 15) * 60 + s

# Load baseline trades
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

# Load adv_expand trades
df_adv = pd.read_csv("research/council/adv_expand_all_trades.csv")

daily_rows = []
for d in non_expiry_days:
    # Episodes on this day
    day_eps = episodes[episodes['day'] == d]
    n_eps = len(day_eps)
    max_gain_ep = day_eps['atm_pts_gain'].max() if n_eps > 0 else 0.0
    best_ep_side = day_eps.loc[day_eps['atm_pts_gain'].idxmax()]['side'] if n_eps > 0 else '-'
    best_ep_time = day_eps.loc[day_eps['atm_pts_gain'].idxmax()]['time_start'] if n_eps > 0 else '-'
    
    # Baseline
    b_day = df_base[df_base['day'] == d]
    b_trades = len(b_day)
    b_pts = float(b_day['pnl_pts'].sum()) if b_trades > 0 else 0.0
    b_wins = int((b_day['pnl_pts'] > 0).sum()) if b_trades > 0 else 0
    b_rs = float(b_day['pnl_rs'].sum()) if b_trades > 0 else 0.0
    
    # Trapped
    b_trap = b_day[b_day['is_trapped']]
    n_trap = len(b_trap)
    trap_loss = float(b_trap['pnl_pts'].sum()) if n_trap > 0 else 0.0
    
    # Filtered
    b_filt = b_day[~b_day['is_trapped']]
    f_trades = len(b_filt)
    f_pts = float(b_filt['pnl_pts'].sum()) if f_trades > 0 else 0.0
    f_wins = int((b_filt['pnl_pts'] > 0).sum()) if f_trades > 0 else 0
    
    # Adv expand
    a_day = df_adv[df_adv['day'] == d]
    a_trades = len(a_day)
    a_pts = float(a_day['pts'].sum()) if a_trades > 0 else 0.0
    a_wins = int((a_day['pts'] > 0).sum()) if a_trades > 0 else 0
    
    # Combined
    comb_pts = f_pts + a_pts
    comb_trades = f_trades + a_trades
    comb_wins = f_wins + a_wins
    comb_rs = comb_pts * 65.0
    net_improvement = comb_pts - b_pts
    
    daily_rows.append({
        'day': d,
        'weekday': pd.to_datetime(d).day_name()[:3],
        'n_eps': n_eps,
        'best_ep_side': best_ep_side,
        'best_ep_gain': max_gain_ep,
        'best_ep_time': best_ep_time,
        'b_trades': b_trades,
        'b_wins': b_wins,
        'b_pts': b_pts,
        'b_rs': b_rs,
        'n_trap': n_trap,
        'trap_saved': -trap_loss,
        'f_trades': f_trades,
        'f_wins': f_wins,
        'f_pts': f_pts,
        'a_trades': a_trades,
        'a_wins': a_wins,
        'a_pts': a_pts,
        'comb_trades': comb_trades,
        'comb_wins': comb_wins,
        'comb_pts': comb_pts,
        'comb_rs': comb_rs,
        'net_improvement': net_improvement,
    })

res_df = pd.DataFrame(daily_rows)
res_df.to_csv("research/council/day_by_day_full_comparison.csv", index=False)
print("Saved day_by_day_full_comparison.csv")

print("\n" + "="*110)
print(f"{'Date':10s} {'Day':4s} | {'Expansions':10s} {'Top Move':18s} | {'Base PnL':10s} | {'Vetoed':10s} | {'adv_exp':10s} | {'COMBINED':12s} | {'NET GAIN':12s}")
print("="*110)
for _, r in res_df.iterrows():
    top_str = f"{r['best_ep_side']} +{r['best_ep_gain']:.1f}pt ({r['best_ep_time']})"
    print(f"{r['day']:10s} {r['weekday']:4s} | {r['n_eps']:2d} moves   {top_str:18s} | {r['b_pts']:+7.2f} pt | {r['f_pts']:+7.2f} pt | {r['a_pts']:+7.2f} pt | {r['comb_pts']:+8.2f} pt | {r['net_improvement']:+8.2f} pt")
print("="*110)
tot_base = res_df['b_pts'].sum()
tot_filt = res_df['f_pts'].sum()
tot_adv = res_df['a_pts'].sum()
tot_comb = res_df['comb_pts'].sum()
tot_gain = res_df['net_improvement'].sum()
tot_comb_rs = res_df['comb_rs'].sum()
print(f"TOTAL: 18 Sessions | Base: {tot_base:+7.2f} pt | Filtered: {tot_filt:+7.2f} pt | Adv: {tot_adv:+7.2f} pt | Combined: {tot_comb:+8.2f} pt (Rs {tot_comb_rs:+10,.0f}) | NET GAIN: {tot_gain:+8.2f} pt")
print("="*110)
