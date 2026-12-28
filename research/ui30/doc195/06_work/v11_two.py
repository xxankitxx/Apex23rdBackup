"""The two flagged prices that neither second of the archive explains, and the wrong one: last, bid and ask around the purchase."""
import hdr, csv, numpy as np
want={('2026-12-22','14:20:09'),('2026-12-23','09:33:48'),('2026-10-19','09:44:11')}
G=list(csv.DictReader(open('D:/ApexOptions/docs/195G_ACCOUNT_FILLS_25DEC.csv',encoding='utf-8-sig')))
b=max(G,key=lambda g:float(g['outcome_rs'])); print('best trade of the account',b['session'],b['time_in'],b['outcome_rs'],'|',b['quality_flags'] or 'not flagged')
for g in G:
    if (g['session'],g['time_in']) not in want: continue
    f=np.load(f"D:/ApexOptions/research/books25dec/px/{g['session']}.npz",allow_pickle=False); k=[str(x) for x in f['keys']]; m=f['a'][k.index(g['key'])]; i=int(float(g['t_in']))-int(f['base'])
    print(g['session'],g['time_in'],g['key'],'paid',g['paid_per_unit'],'ledger entry_bid/ask',g['entry_bid'],g['entry_ask'],'trigger',g['trigger_ltp'],'t_in',g['t_in'])
    for j in range(i-3,i+3): print('    second',j-i,[round(float(x),2) for x in m[j][:5]])
