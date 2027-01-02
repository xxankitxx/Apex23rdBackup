import pickle,json,collections,datetime as dt,numpy as np
T={k:pickle.load(open(f"D:/ApexOptions/research/box1jan/{k}_g.pkl","rb")) for k in("older","recent")}
E={}
for l in open("D:/ApexOptions/research/live23dec/M/out2/hist.jsonl"):
    j=json.loads(l); E[j['day']]=j.get('exp')
def s(a):
    a=np.array(a,float); return f"lost {(a<=0).sum():3}/{len(a):3} {100*(a<=0).mean():3.0f}% avg {a.mean():+6.2f} +-{1.96*a.std()/max(1,len(a))**.5:4.1f}" if len(a) else "-"
for b in('apex_edge','spot_orb45'):
  for k,v in T.items():
    g=collections.defaultdict(list)
    for d,x,q in v:
        for t in q:
            if t['b']==b:
                if k=='older': n=(dt.date.fromisoformat(E[d])-dt.date.fromisoformat(d)).days
                else: n=t['dte']  # actual contract date, including holiday shifts
                g[n].append(t['ret'])
    print(b,k); [print('   days to expiry',n,s(a)) for n,a in sorted(g.items())]
import glob,re
for f in sorted(glob.glob('D:/ApexOptions/data/paper/20*.json')):
    d=f[-15:-5]
    if d<'2026-12-08': continue
    D=json.load(open(f)); D=D.get('books',D)
    ts=(D.get('apex_edge') or {}).get('trades',[])
    if ts and ts[0].get('dte_in')==0: print(d,[(t['time_in'],t['rr'],round(t['ret_pct'],1),t['reason'][:12],t['why'][:95]) for t in ts])
