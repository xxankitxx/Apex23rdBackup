import rules as RU; from rules import *; rng=np.random.default_rng(3)
S={'today':{},'lock 12/10':dict(arm=12),'lock 12/12':dict(arm=12,tr=12),'lock 15/10':dict(arm=15)}
A=run(S)
# floor +10/+3 on the same paths
T2=[r for r in two()]; LV=pickle.load(open(H+'live.pkl','rb')); n=0
for r,a in zip(T2+LV,A):
    live=a['set']=='live'; P=r['ltp'] if live else r['P'][300:]; e=r['e']; m=len(P); run_=np.fmax.accumulate(np.r_[e,P[1:]]); c=(run_>=e*1.10)&(P<=e*1.03); c[0]=False; t=first(c); tb=a['o']['today'][1]
    if t is None or t>=tb: a['o']['floor 10/3']=a['o']['today']
    else: j=min(t+1,m-1); a['o']['floor 10/3']=((100*(float(r['bid'][j])/(r['ask'] if r['ask']>0 else e)-1)-.30) if live else 100*(float(P[j])/e-1)-.51,t,'FLOOR')
for nmz,z in(('LIVE',[a for a in A if a['set']=='live']),('LIVE no 8 Dec',[a for a in A if a['set']=='live' and a['day']!='2026-12-08']),('TWO YEARS',[a for a in A if a['set']=='book']),('CONTROL',[a for a in A if a['set']=='any'])):
    D=sorted({a['day'] for a in z}); ix={d:i for i,d in enumerate(D)}; I=rng.integers(0,len(D),(4000,len(D))); b=np.array([a['o']['today'][0] for a in z]); odd=np.array([ix[a['day']]%2==0 for a in z]); q=np.array([ix[a['day']] for a in z])
    print('==',nmz,len(z),'days',len(D))
    for k in list(S)+['floor 10/3']:
        v=np.array([a['o'][k][0] for a in z]); ch=v-b; s=np.bincount(q,ch,len(D));c=np.bincount(q,minlength=len(D)); lo,hi=np.percentile(s[I].sum(1)/c[I].sum(1),[.5,99.5]); dd=np.bincount(q,v,len(D))
        print(f"{k:10} lost {(v<=0).sum()} worse than -5 %: {(v<-5).sum()} | wins over +15: {(v>15).sum()} | mean {v.mean():+.2f} sum {v.sum():+.0f} | change {ch.mean():+.2f} ({lo:+.2f} to {hi:+.2f}) odd {ch[odd].mean():+.2f} even {ch[~odd].mean():+.2f} | losing days {(dd<0).sum()} | losers helped {((b<=0)&(ch>.05)).sum()} {ch[b<=0].sum():+.0f}, winners cut {((b>0)&(ch<-.05)).sum()} {ch[b>0].sum():+.0f}")
for a in A:
    if a['set']=='live':
        d=[k for k in a['o'] if abs(a['o'][k][0]-a['o']['today'][0])>.05]
        if d: print(a['day'][5:],a['tm'],a['c'],'today %+.1f'%a['o']['today'][0],{k:round(a['o'][k][0],1) for k in d})
