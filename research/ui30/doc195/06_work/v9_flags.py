"""The 52 flagged account trades: is the price paid really wrong? Price paid against the archive's last price in the same second and in the second before (the archive keeps the LAST price of each second)."""
import hdr, csv, json, numpy as np
G=list(csv.DictReader(open('D:/ApexOptions/docs/195G_ACCOUNT_FILLS_25DEC.csv',encoding='utf-8-sig'))); F=[g for g in G if g['quality_flags']]; z=None; out=[]
for g in sorted(F,key=lambda x:x['session']):
    r=dict(day=g['session'],time=g['time_in'],flags=g['quality_flags'],basis=g['basis'],res=float(g['outcome_rs']),near=float(g['near_record_pct'] or 'nan'),hi=float(g['high_bid_pct']),lo=float(g['low_bid_pct']),first=float(g['first_net_rs']),best=float(g['best_net_rs']),paid=float(g['paid_per_unit']))
    if 'price' in g['quality_flags']:
        if z is None or z[0]!=g['session']:
            f=np.load(f"D:/ApexOptions/research/books25dec/px/{g['session']}.npz",allow_pickle=False); z=(g['session'],[str(k) for k in f['keys']],f['a'],int(f['base']))
        m=z[2][z[1].index(g['key'])]; i=int(float(g['t_in']))-z[3]; r['same']=round(float(m[i,0]),2); r['before']=round(float(m[i-1,0]),2); r['frac']=round(float(g['t_in'])%1,2)
        r['ok_before']=abs(r['before']/r['paid']-1)<=.01; r['exact_before']=abs(r['before']-r['paid'])<.006
    out.append(r)
json.dump(out,open('flags52.json','w'))
P=[r for r in out if 'same' in r]; print('flagged',len(out),'| for the price',len(P),'| within 1 % of the second before',sum(r['ok_before'] for r in P),'| equal to it to the paisa',sum(r['exact_before'] for r in P),'| bought in the first tenth of a second',sum(r['frac']<.1 for r in P))
print('not matched by the second before:'); [print('  ',r['day'],r['time'],'paid',r['paid'],'same second',r['same'],'before',r['before'],'part of second',r['frac'],r['basis'],'result',round(r['res'])) for r in P if not r['ok_before']]
gap=[r for r in out if r['flags'].replace('price alignment','').strip(', ')]; print('flagged for a gap',len(gap),'| price only',sum(r['flags']=='price alignment' for r in out),'| would pass after the repair',sum(r['flags']=='price alignment' and r['ok_before'] for r in out))
L=[r for r in out if r['res']<0]; print('flagged losers',len(L),'never above cost',sum(r['best']<=0 for r in L),'small',sum(r['best']>0 and r['hi']<5 for r in L),'5 % up',sum(r['best']>0 and r['hi']>=5 for r in L),'| flagged winners',len(out)-len(L),'first mark red',sum(r['first']<0 for r in out if r['res']>0),'| best flagged',max((r['res'],r['day'],r['time']) for r in out))
