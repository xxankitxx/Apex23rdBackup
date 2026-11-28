"""
Full 18-Session Backtest of adv_expand (Advance Expansion Index Engine)
across all pure non-expiry days in data/research/ds_v2/.
"""
import os, sys
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import numpy as np
import pandas as pd
from apex import fastlab as FL

all_days = FL.days()
non_expiry_days = [d for d in all_days if not FL.load_day(d).dte0]
print(f"Running backtest across {len(non_expiry_days)} non-expiry sessions...")

all_trades = []
day_summaries = []

for day in non_expiry_days:
    D = FL.load_day(day)
    L = FL.live_day(D)
    trades = FL.play(D, L, "adv_expand")
    
    if len(trades) > 0:
        tdf = pd.DataFrame(trades)
        tdf["pts"] = tdf["x"] - tdf["e"]
        all_trades.append(tdf)
        
        n = len(tdf)
        wins = (tdf["pts"] > 0).sum()
        win_rate = (wins / n) * 100.0
        tot_pts = tdf["pts"].sum()
        avg_pts = tdf["pts"].mean()
        avg_ret = tdf["ret"].mean()
        tot_ret = tdf["ret"].sum()
        
        day_summaries.append({
            "day": day,
            "trades": n,
            "wins": wins,
            "win_rate": win_rate,
            "tot_pts": tot_pts,
            "avg_pts": avg_pts,
            "tot_ret": tot_ret,
            "avg_ret": avg_ret,
        })
    else:
        day_summaries.append({
            "day": day,
            "trades": 0,
            "wins": 0,
            "win_rate": 0.0,
            "tot_pts": 0.0,
            "avg_pts": 0.0,
            "tot_ret": 0.0,
            "avg_ret": 0.0,
        })

df_days = pd.DataFrame(day_summaries)
df_all_trades = pd.concat(all_trades, ignore_index=True) if all_trades else pd.DataFrame()

df_all_trades.to_csv("research/council/adv_expand_all_trades.csv", index=False)
df_days.to_csv("research/council/adv_expand_day_summary.csv", index=False)

print("\n" + "="*70)
print("ADV_EXPAND 18-DAY BACKTEST SUMMARY:")
print("="*70)
print(f"Total Sessions: {len(df_days)}")
print(f"Total Trades: {len(df_all_trades)}")
if len(df_all_trades) > 0:
    n_wins = (df_all_trades['pts'] > 0).sum()
    n_losses = (df_all_trades['pts'] <= 0).sum()
    win_rate = (n_wins / len(df_all_trades)) * 100.0
    tot_pts = df_all_trades['pts'].sum()
    avg_pts = df_all_trades['pts'].mean()
    tot_ret = df_all_trades['ret'].sum()
    avg_ret = df_all_trades['ret'].mean()
    
    gross_win_pts = df_all_trades[df_all_trades['pts'] > 0]['pts'].sum()
    gross_loss_pts = abs(df_all_trades[df_all_trades['pts'] <= 0]['pts'].sum())
    profit_factor = (gross_win_pts / gross_loss_pts) if gross_loss_pts > 0 else np.nan
    
    print(f"Win / Loss: {n_wins} Wins / {n_losses} Losses")
    print(f"Win Rate: {win_rate:.1f}%")
    print(f"Total Points PnL: {tot_pts:+.2f} pts")
    print(f"Average Points per Trade: {avg_pts:+.2f} pts")
    print(f"Total Cumulative Return: {tot_ret:+.2f}%")
    print(f"Average Return per Trade: {avg_ret:+.2f}%")
    print(f"Profit Factor: {profit_factor:.2f}")
    
    print("\nPer-Day Performance Breakdown:")
    for _, row in df_days.iterrows():
        print(f"  {row['day']} | Trades: {int(row['trades']):2d} | Win Rate: {row['win_rate']:5.1f}% | PnL Pts: {row['tot_pts']:+7.2f} pts | Ret: {row['tot_ret']:+6.1f}%")
print("="*70)
