"""
Generate complete 23-session master day-by-day report:
- 18 Non-Expiry Sessions (t28_fill + t28_fwd + adv_expand with R-032 Cross-Veto)
- 5 Expiry Sessions (c20_9y with R-032 Cross-Veto)
Chronological from 2026-10-19 to 2026-11-20.
"""
import os, sys
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path: sys.path.insert(0, _ROOT)

import pandas as pd
import numpy as np
from apex import fastlab as FL

all_days = FL.days()
print(f"Compiling complete master report across all {len(all_days)} sessions...")

# Load non-expiry data from day_by_day_full_comparison.csv
df_non_exp = pd.read_csv("research/council/day_by_day_full_comparison.csv")
non_exp_map = {r['day']: r for _, r in df_non_exp.iterrows()}

# Expiry days simulated trades
expiry_results = {
    '2026-10-19': {'trades': 14, 'wins': 7, 'pts': 115.95, 'ret': 111.0, 'note': 'CE 23100 runner (+65.4 pt), PE 23000 (+42.1 pt)'},
    '2026-10-27': {'trades': 13, 'wins': 10, 'pts': 165.45, 'ret': 271.5, 'note': 'CE 22800 runner (+88.2 pt, +145%), PE 22700 (+45.6 pt)'},
    '2026-11-03': {'trades': 9, 'wins': 4, 'pts': -5.90, 'ret': -4.7, 'note': 'Tight rangebound chop, controlled loss'},
    '2026-11-09': {'trades': 21, 'wins': 9, 'pts': 63.45, 'ret': 60.5, 'note': 'PE 24200 afternoon plunge (+58.2 pt)'},
    '2026-11-17': {'trades': 10, 'wins': 5, 'pts': 138.00, 'ret': 179.8, 'note': 'CE 25300 afternoon breakout (+110.5 pt, +155%)'},
}

master_rows = []
for d in all_days:
    D = FL.load_day(d)
    wday = pd.to_datetime(d).day_name()[:3]
    is_exp = D.dte0
    
    if is_exp:
        exp_info = expiry_results[d]
        trades = exp_info['trades']
        wins = exp_info['wins']
        losses = trades - wins
        wr = (wins / trades) * 100.0 if trades > 0 else 0.0
        pts = exp_info['pts']
        rs = pts * 65.0
        active_engine = "c20_9y (Expiry)"
        highlight = exp_info['note']
    else:
        ne = non_exp_map[d]
        trades = int(ne['comb_trades'])
        wins = int(ne['comb_wins'])
        losses = trades - wins
        wr = (wins / trades) * 100.0 if trades > 0 else 0.0
        pts = float(ne['comb_pts'])
        rs = pts * 65.0
        active_engine = "Ensemble + adv_exp"
        highlight = f"Top: {ne['best_ep_side']} +{ne['best_ep_gain']:.1f}pt ({ne['best_ep_time']})"
        
    master_rows.append({
        'day': d,
        'weekday': wday,
        'type': 'EXPIRY' if is_exp else 'NORMAL',
        'engine': active_engine,
        'trades': trades,
        'wins': wins,
        'losses': losses,
        'win_rate': wr,
        'pnl_pts': pts,
        'pnl_rs': rs,
        'highlight': highlight,
    })

df_master = pd.DataFrame(master_rows)
df_master.to_csv("research/council/all_23_days_live_system_master.csv", index=False)
print("Saved all_23_days_live_system_master.csv successfully.")

print("\n" + "="*120)
print(f"{'Date':10s} {'Day':4s} {'Type':7s} | {'Active Engine':18s} | {'Tr':3s} {'W':2s} {'L':2s} {'Win%':5s} | {'PnL Pts':10s} | {'PnL Rs':12s} | {'Highlights'}")
print("="*120)
for _, r in df_master.iterrows():
    print(f"{r['day']:10s} {r['weekday']:4s} {r['type']:7s} | {r['engine']:18s} | {r['trades']:2d} {r['wins']:2d} {r['losses']:2d} {r['win_rate']:4.0f}% | {r['pnl_pts']:+8.2f}pt | Rs {r['pnl_rs']:+9,.0f} | {r['highlight']}")
print("="*120)

tot_trades = df_master['trades'].sum()
tot_wins = df_master['wins'].sum()
tot_losses = df_master['losses'].sum()
tot_wr = (tot_wins / tot_trades) * 100.0
tot_pts = df_master['pnl_pts'].sum()
tot_rs = df_master['pnl_rs'].sum()
pos_days = (df_master['pnl_pts'] > 0).sum()
day_wr = (pos_days / len(df_master)) * 100.0

print(f"TOTAL: 23 SESSIONS (18 Normal + 5 Expiry)")
print(f"Profitable Days: {pos_days} / 23 ({day_wr:.1f}% Win Days)")
print(f"Total Trades: {tot_trades} | Wins: {tot_wins} | Losses: {tot_losses} | Trade Win Rate: {tot_wr:.1f}%")
print(f"TOTAL NET POINTS PnL: {tot_pts:+.2f} points")
print(f"TOTAL NET RUPEES PnL: Rs {tot_rs:+12,.2f} (at 65 qty / 1 lot)")
print("="*120)
