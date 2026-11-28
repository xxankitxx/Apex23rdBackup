import os, sys
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path: sys.path.insert(0, _ROOT)
import json, numpy as np, pandas as pd
from apex import fastlab as FL
from apex import config
from apex.engine.council import adv_expand

days = FL.days()
expiry_days = ['2026-10-19', '2026-10-27', '2026-11-03', '2026-11-09', '2026-11-17']
non_expiry_days = [d for d in days if d not in expiry_days]

# 1. Run upgraded adv_expand (with 10:10-10:55 Post-Open Exhaustion Chop Guard)
orig_sig = adv_expand.Strategy._signal
def patched_sig(self, i, D):
    # 10:10 to 10:55 is i between 3300 and 6000 seconds
    if 3300 <= i <= 6000:
        return None
    return orig_sig(self, i, D)
adv_expand.Strategy._signal = patched_sig

upgraded_adv_trades = {}
for d in non_expiry_days:
    D = FL.load_day(d)
    L = FL.live_day(D)
    tr = FL.play(D, L, 'adv_expand')
    upgraded_adv_trades[d] = tr

adv_expand.Strategy._signal = orig_sig

# 2. Filter baseline paper trades with Rule R-032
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

df_base['is_trapped'] = df_base.index.isin(trapped_indices)
df_base_filtered = df_base[~df_base['is_trapped']]

# 3. Assemble trade sequences for all 23 days
all_upgraded_trades = {}
for d in days:
    if d in expiry_days:
        D = FL.load_day(d)
        L = FL.live_day(D)
        tr = FL.play(D, L, 'c20_9y')
        all_upgraded_trades[d] = sorted(tr, key=lambda x: x['i_in'])
    else:
        adv_d = upgraded_adv_trades[d]
        base_d = df_base_filtered[df_base_filtered['day'] == d]
        comb = []
        for r in adv_d:
            comb.append({
                'i_in': int(r['i_in']),
                'e': float(r['e']),
                'x': float(r['x']),
                'side': r['side'],
                'K': float(r['K']),
                'ret': float(r['ret']),
                'tag': r['why'],
                'src': 'adv_expand_upgraded'
            })
        for _, r in base_d.iterrows():
            comb.append({
                'i_in': int(r['t_in_s']),
                'e': float(r['entry']),
                'x': float(r['exit']),
                'side': r['rr'],
                'K': float(r['strike']),
                'ret': float(r['ret_pct']),
                'tag': r['why'],
                'src': 'baseline_filtered'
            })
        comb.sort(key=lambda x: x['i_in'])
        all_upgraded_trades[d] = comb

# 4. Simulate Fresh Rs 1 Lakh Daily Reset
res = []
cum_pnl = 0.0
for d in days:
    is_exp = d in expiry_days
    wday = pd.to_datetime(d).day_name()[:3]
    cap = 100000.0
    trades = all_upgraded_trades[d]
    n_taken, wins, losses = 0, 0, 0
    lots_list = []
    pts_sum = 0.0
    for t in trades:
        px = float(t['e'])
        if px <= 0: continue
        lots = int(cap // (px * config.LOT_SIZE))
        if lots < 1: continue
        qty = lots * config.LOT_SIZE
        exit_px = float(t['x'])
        pts = exit_px - px
        pnl = round(pts * qty, 2)
        cap = round(cap + pnl, 2)
        n_taken += 1
        lots_list.append(lots)
        pts_sum += pts
        if pnl > 0: wins += 1
        elif pnl < 0: losses += 1
    day_pnl = round(cap - 100000.0, 2)
    cum_pnl = round(cum_pnl + day_pnl, 2)
    ret_pct = round((day_pnl / 100000.0) * 100, 2)
    res.append({
        'day': d, 'wday': wday, 'type': 'EXPIRY' if is_exp else 'NORMAL',
        'start_cap': 100000.0, 'end_cap': cap, 'day_pnl_rs': day_pnl, 'day_ret_pct': ret_pct,
        'cum_pnl_rs': cum_pnl,
        'trades': n_taken, 'w': wins, 'l': losses,
        'lots_range': f'{min(lots_list)}-{max(lots_list)}' if lots_list else '0',
        'pts': round(pts_sum, 2)
    })

df_up = pd.DataFrame(res)
df_up.to_csv('research/council/upgraded_fresh_1lakh_compounding.csv', index=False)
print(df_up.to_string())

prev_profit = 1225366.98
new_profit = float(df_up['day_pnl_rs'].sum())
prev_pts = 791.70
new_pts = float(df_up['pts'].sum())

print(f'\n=== 100-AGENT LOSS REDUCTION RESULTS ===')
print(f'Previous Live Profit: Rs {prev_profit:,.2f} ({prev_pts:+.2f} pts)')
print(f'Upgraded Live Profit: Rs {new_profit:,.2f} ({new_pts:+.2f} pts)')
print(f'Net Profit Increase: +Rs {new_profit - prev_profit:,.2f} (+{new_pts - prev_pts:+.2f} pts, +{(new_profit/prev_profit - 1)*100:.1f}%)')
