"""A7 live record: every live Opening-range trade in the paper books, distance from Nifty's open at the buy."""
import json,glob,os,numpy as np,csv
R='D:/ApexOptions/'; K={(r['day'],r['time_in'][:5]):r for r in csv.DictReader(open(R+'research/live23dec/K/trades.csv')) if r['book']=='spot_orb45'}
n=0;out=[]
for f in sorted(glob.glob(R+'data/paper/2026-*.json')):
    d=os.path.basename(f)[:-5]; b=json.load(open(f,encoding='utf-8')).get('spot_orb45')
    if not b or not b.get('trades'): continue
    g=R+f'research/reprice7dec/out/spot_{d}.npz'; o=None
    if os.path.exists(g):
        s=np.load(g)['spot']; s=s[np.isfinite(s)]; o=float(s[0]) if len(s) else None
    for t in b['trades']:
        s=1 if t['rr']=='CE' else -1; k=K.get((d,t['time_in'][:5])); m=None
        if o and t.get('spot_in'): m=100*(t['spot_in']/o-1)*s
        out.append((d,t['time_in'],t['rr'],m,t.get('ret_pct'),float(k['net_ret']) if k else None,str(t.get('reason'))[:45],t.get('spot_in'),o,b['p'].get('prem_hard_stop')))
for r in out: print(r)
q=[r for r in out if r[3] is not None]; print(len(out),'trades, with distance',len(q))
for nm,z in(('all',q),('from 9 Nov',[r for r in q if r[0]>='2026-11-09'])):
    for x in(.3,.4,.5,.6):
        a=[r[4] for r in z if r[3]>=x]; b=[r[4] for r in z if r[3]<x]; print(nm,x,'far',len(a),'lost',sum(v<=0 for v in a),'mean %+.2f'%(np.mean(a) if a else np.nan),'| near',len(b),'lost',sum(v<=0 for v in b),'mean %+.2f'%np.mean(b))
