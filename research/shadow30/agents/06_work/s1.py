from simx import *
import re
FB=['t28_fill','t28_core_fill','t28_d46_fill']; EX=['t28_gap','t28_ts','t28_gap_ts','t28_mh15','t28_tt8','t28_st20','t28_ivfall','t28_bidpile','t28_fwd']
T=pd.concat([load(p,FB+EX+['random_entry']).assign(per=p) for p in 'ET'],ignore_index=True); T['n']=range(len(T)); T.to_pickle('T.pkl')
S={k:X[k] for k in X}; S.update({'tt8+mh15':dict(X['tt8'],mh=900),'tt8+ts':dict(X['tt8'],ts=240),'tt8+mh15+ts':dict(X['tt8'],mh=900,ts=240)})
OUT=[]; memo={}
def go(D,r,o,name,f=None,i=None):
    a=(r.day,B.key(r),D.sec(r.t_in) if i is None else i,name,r.kind,r.origin if r.kind=='pb' else 0)
    if a not in memo: memo[a]=run(D,r,o,f,i)
    n,s,w=memo[a]; OUT.append((r.n,name,n,a[2],s,w))
for day,g in T[T.book!='random_entry'].groupby('day'):
    D=B.day(day); memo.clear()
    for r in g.itertuples():
        if r.kind!='fill':
            for nm,o in S.items():
                if r.book!='t28_fwd' and r.book in('t28_gap','t28_ivfall','t28_bidpile') or nm in('base','cushion','tt8','mh15'): go(D,r,o,nm)
        elif r.book in FB:
            c=CUSH if r.book=='t28_fill' else {}
            t='c' if c else ''
            for nm,f in (('f10/7',(10,7)),('f15/7',(15,7)),('f20/10',(20,10))): go(D,r,c,nm+t,f)
            go(D,r,dict(X['tt8'],hs=7.),'ftrail',(999,999))
            m=re.search(r'(high|low) ([\d.]+) and held',r.why_full or '')
            if m:
                L=float(m[2]); d=1 if r.rr=='CE' else -1; i=D.sec(r.t_in); sp=D.spot
                for x in(3,5,8):
                    hit=None
                    for j in range(i,min(i+121,B.N-5)):
                        q=(sp[j]-L)*d
                        if q<-3: break
                        if q>=x: hit=j+1; break
                    if hit: go(D,r,c,f'w{x}',(10,7),hit)
                    else: OUT.append((r.n,f'w{x}',np.nan,-1,-1,'none'))
pd.DataFrame(OUT,columns='n set net i s why'.split()).to_pickle('s1.pkl'); print(len(OUT))
