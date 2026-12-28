"""Every live Opening-range entry (19 Oct to 23 Dec) replayed on recorded seconds with today's exits and the four ideas."""
import sys,json,glob,os; src=open('exits.py').read().split("days=sorted(d for d")[0]; sys.argv=['exits.py','2026-10','2026-12']; __file__=os.path.abspath('exits.py'); exec(src)
out=[]
for f in sorted(glob.glob('D:/ApexOptions/data/paper/2026-1*.json')):
    day=os.path.basename(f)[:-5]; b=json.load(open(f,encoding='utf-8')).get('spot_orb45') or {}
    if not b.get('trades') or not os.path.exists(f'D:/ApexOptions/research/itm5dec/out/opt_{day}.npz') or not os.path.exists(f'D:/ApexOptions/research/reprice7dec/out/spot_{day}.npz'): continue
    try: s=sim.load_rec(day,False)
    except Exception as x: print(day,'error',x); continue
    for t in b['trades']:
        h,m,x=map(int,t['time_in'].split(':')); i=h*3600+m*60+x-33300; k=(float(t['strike']),t['rr']); d=1 if t['rr']=='CE' else -1
        if k not in s.P: print(day,k,'no path'); continue
        R={q:(round(100*(v[1]/v[3]-1),2),v[0]-i,v[2]) for q in RULES for v in [play(s,k,i,d,q)]}
        g=100*(t['spot_in']/float(s.spot[0])-1)*d; out.append(dict(day=day,t=t['time_in'],g=g,ret=t['ret_pct'],R=R)); print(day,t['time_in'],t['rr'],'%.2f'%g,'live %.1f'%t['ret_pct'],R,flush=True)
json.dump(out,open('live_ex.json','w'),default=float)
N=lambda r:r-.55
for nm,z in(('all',out),('from 9 Nov',[r for r in out if r['day']>='2026-11-09'])):
    for w,f in(('refused by 0.5',lambda r:r['g']>=.5),('kept',lambda r:r['g']<.5)):
        q=[N(r['R']['base'][0]) for r in z if f(r)]; l=[r['ret'] for r in z if f(r)]; print(nm,w,len(q),"today's exits: lost",sum(v<=0 for v in q),'mean %+.2f sum %+.1f'%(np.mean(q),sum(q)),'| as traded: lost',sum(v<=0 for v in l),'mean %+.2f'%np.mean(l))
    for q in RULES[1:]:
        c=[r['R'][q][0]-r['R']['base'][0] for r in z]; b=np.array([N(r['R']['base'][0]) for r in z]); a=np.array([N(r['R'][q][0]) for r in z])
        print(nm,q,'of',len(z),'changed',sum(abs(v)>.01 for v in c),'mean change %+.2f'%np.mean(c),'lost',(b<=0).sum(),'->',(a<=0).sum(),'losers cut',((b<=0)&(a>0)).sum(),'winners lost',((b>0)&(a<=0)).sum())
