import sys, json, numpy as np, pandas as pd
sys.path[:0] = ['D:/ApexOptions/research/shadow30', 'D:/ApexOptions/research/books25dec']
import bench30 as Q
T = pd.concat([Q.t30().assign(period='last30'), Q.early().assign(period='early16')]); rows = []
for d in Q.DAYS:
    b = json.loads(open(f'D:/ApexOptions/data/paper/{d}.json', 'rb').read()); b = b.get('books', b)
    for k, v in b.items():
        if not isinstance(v, dict): continue
        for t in v.get('trades', []):
            if t.get('t_in'): rows.append((d, k, round(t['t_in'], 2), t.get('fill_slip'), t.get('trigger_ltp'), t.get('fill_delay_s'), t.get('iv_rise_in'), t.get('delta_in'), t.get('phase_in'), (t.get('conviction') or {}).get('score')))
X = pd.DataFrame(rows, columns='day book k slip trigger_ltp fill_delay iv_rise delta phase score'.split()).drop_duplicates(['day', 'book', 'k'])
T['k'] = T.t_in.round(2); T = T.merge(X, on=['day', 'book', 'k'], how='left').drop(columns='k')
T['slip_pct'] = (T.ask / T.trigger_ltp - 1) * 100
c, p = T.cost, T.peak_bid
T['before_cost'] = c + T.spread_pct + .30
T['how'] = np.select([c > 0, p < 1, p < 5, p < 10], ['WON', 'STRAIGHT', 'SMALL_UP', 'UP_5'], 'UP_10')
T['costs_only'] = (c <= 0) & (T.before_cost > 0)
q = T[T.period == 'last30'].drop_duplicates(['day', 'rr', 'strike', 't_in'])
lim = {k: round(float(q[k].quantile(.8)), 2) for k in ('prem60', 'vs_avg10', 'slip_pct', 'spread_pct', 'iv_rise')}
T['dear_n'] = sum((T[k] >= v).astype(int) for k, v in lim.items()); T['dear'] = T.dear_n >= 2
T['minute'] = ((T.t_in + 19800) % 86400 // 60 - 555).astype(int); T['trade'] = T.groupby(['day', 'rr', 'strike', T.t_in.round(), T.t_out.round()], dropna=False).ngroup()
T.to_pickle('D:/ApexOptions/research/loss30/facts.pkl'); print(len(T), T.trade.nunique(), lim); print(T.slip_pct.isna().mean(), T.iv_rise.isna().mean())
L = T[T.period == 'last30']; g = L.groupby('book')
B = g.agg(trades=('cost', 'size'), lost=('cost', lambda v: (v <= 0).sum()), avg=('cost', 'mean'), avg_before=('before_cost', 'mean'), dear=('dear', 'sum')).round(2)
for h in ('STRAIGHT', 'SMALL_UP', 'UP_5', 'UP_10'): B[h] = g.how.apply(lambda v: (v == h).sum()); B[h + '_sum'] = L[L.how == h].groupby('book').cost.sum().round(0)
B['costs_only'] = g.costs_only.sum(); B['dear_avg'] = L[L.dear].groupby('book').cost.mean().round(2); B['fair_avg'] = L[~L.dear].groupby('book').cost.mean().round(2)
B.to_csv('D:/ApexOptions/research/loss30/losses.csv'); U = L.drop_duplicates('trade'); print(U.how.value_counts(), U.groupby('how').cost.agg(['mean', 'sum']).round(2)); print(U.groupby('dear').cost.agg(['size', 'mean', lambda v: (v <= 0).mean()]).round(3)); print(U.groupby('dear_n').cost.agg(['size', 'mean']).round(2))
print(B.loc[['apex_edge', 'spot_orb45', 'c20_9y', 'random_entry']].T)
