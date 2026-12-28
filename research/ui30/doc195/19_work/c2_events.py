"""The event pass with honest controls (change 1 of the design). Prints counts only.   py c2_events.py FROM TO -> e2_FROM.npz (UP), o2_FROM.npz (DOWN, traded in the opposite option), pool_FROM.npy
A = every equal moment of the day (as asked; known to flatter itself). N1 = the next equal moment later the same day, after the last sale. N5 = mean of the first five, a minute or more apart.
B1 = as N1, the last five minutes' move equal too. Pool: sums over options within 150 points of NIFTY, whether they broke or not, for the control from other days."""
from core import *
import pickle
a,z=int(sys.argv[1]),int(sys.argv[2]); t0=time.time(); c=collections.Counter(); DD=strike_days(); nan3=(np.nan,)*3
DOC={(r[0],r[1],int(r[2])) for r in pickle.load(open(W+'b1_rows.pkl','rb')) if r[5]=='UP'}
EDGE=[0.]
while EDGE[-1]<60: EDGE.append(EDGE[-1]+max(.2,.1*EDGE[-1]))
EDGE=np.array([-x for x in EDGE[:0:-1]]+EDGE); NB=len(EDGE)+1; PC=np.array([50.,100.,200.]); TC=np.array([2700,8100,15300])     # price classes; clock classes 10:00, 11:30, 13:30
UP=collections.defaultdict(list); OP=collections.defaultdict(list); pool=np.zeros((z-a,2,4,4,NB,7),np.float64)
for di,day in enumerate(DD[a:z]):
    w=Week(day); exp=w.expiry==day; C={}; raw=up_events(day,w); byk=collections.defaultdict(list); s_all=np.arange(w.N)
    for x in raw: byk[x[1]].append(x[0])
    f1={(x[0],x[1]) for x in spaced(raw)}; f6={(x[0],x[1]) for x in spaced(raw,600)}
    with np.load(PX+day+'.npz') as f: ks=list(map(str,f['keys'])); ark=set(ks); spot=f['a'][ks.index('NIFTY|SPOT'),900:900+w.N,0].astype(float)
    def cd(k):
        if k in C: return C[k]
        b,ak,m,age=w.q(k); R,G=outcomes(b,ak,m,age,day); mv=move(m,age,60); m5=move(m,age,300)
        win=(s_all>=FIRST-1)&(s_all<=LAST-1)&np.isfinite(mv)&np.isfinite(R).all(0); el=np.flatnonzero(win&~recent(byk.get(k,[]),w.N)); C[k]=(b,ak,m,mv,m5,win,el,mv[el],np.vstack([R,G])); return C[k]
    def look(k,d):
        b,ak,m,mv,m5,win,el,me,V=cd(k)
        if not (FIRST-1<=d<=LAST-1) or not win[d]: return None
        x=mv[d]; tol=max(.2,.1*abs(x)); q=np.abs(me-x)<=tol; j=el[q]; A=V[:,j].mean(1) if len(j)>=30 else np.full(6,np.nan)
        p=j[np.searchsorted(j,d+602):]; pick=[]; qq=p
        while len(qq) and len(pick)<5: pick.append(int(qq[0])); qq=qq[np.searchsorted(qq,pick[-1]+60):]
        N1=V[:,pick[0]] if pick else np.full(6,np.nan); N5=V[:,pick].mean(1) if pick else np.full(6,np.nan); x5=m5[d]; B1=np.full(3,np.nan)
        if np.isfinite(x5) and len(p):
            y=np.abs(m5[p]-x5)<=max(.5,.2*abs(x5))
            if y.any(): B1=V[:3,p[np.argmax(y)]]
        r=dict(ask=ak[d+1],spread=100*(ak[d+1]/b[d+1]-1),mv=x,mv5=x5,nA=len(j),nN=len(pick),wait=(pick[0]-d)/60 if pick else np.nan,bin=np.searchsorted(EDGE,x,'right'),pc=np.searchsorted(PC,ak[d+1]),tc=np.searchsorted(TC,d))
        for h in range(3): r.update({f'res{h}':V[h,d],f'mid{h}':V[3+h,d],f'A{h}':A[h],f'AG{h}':A[3+h],f'N{h}':N1[h],f'NG{h}':N1[3+h],f'M{h}':N5[h],f'MG{h}':N5[3+h],f'B{h}':B1[h]})
        return r
    for ev,store,down in ((raw,UP,0),(spaced(up_events(day,w,'DOWN')),OP,1)):
        for i,k,lev,names,px in ev:
            t='down ' if down else 'up '; c[t+'all']+=1; kk=k if not down else (k[:-2]+('CE' if k.endswith('PE') else 'PE'))
            r=look(kk,i) if 0<=i<w.N-700 else None
            if r is None: c[t+'late, early or no quote']+=1; continue
            r.update(day=day,exp=exp,i=i,key=k,level=lev,names='+'.join(names),px=px,ark=k in ark,sp180=(i,k) in f1,sp600=(i,k) in f6,doc=(day,k,i+w.t0) in DOC,spot=spot[i])
            if not down:
                b,ak,m,*_=cd(k); r['over']=100*(r['ask']/lev-1); g=m[i+1:i+61]; r['stay']=bool((g>lev).all()); r['at60']=bool(m[i+60]>lev); r['back_s']=0 if r['stay'] else int(np.argmax(g<=lev))+1
                q=look(k,i+60); c['no second look']+=q is None
                for f in ('ask','spread','mv','mv5','nA','nN','wait','bin','pc','tc',*(f'{n}{h}' for n in ('res','mid','A','AG','N','NG','M','MG','B') for h in range(3))): r['L'+f]=np.nan if q is None else q[f]
            for f,v in r.items(): store[f].append(v)
            c[t+'kept']+=1; c['main set']+=(not down) and r['sp180']
    for K in w.K:
        near=np.abs(spot-K)<=150
        if near.sum()<300: continue
        for sd in (0,1):
            k=f"NIFTY|OPT|{w.expiry}|{K}|{'CE' if sd==0 else 'PE'}"
            if not np.isfinite(w.q(k)[2]).any(): continue
            b,ak,m,mv,m5,win,el,me,V=cd(k); e=el[near[el]]
            if not len(e): continue
            ix=np.ravel_multi_index((np.searchsorted(PC,ak[e+1]),np.searchsorted(TC,e),np.searchsorted(EDGE,mv[e],'right')),(4,4,NB))
            for q,v in enumerate((np.ones(len(e)),*V[:,e])): pool[di,sd,...,q]+=np.bincount(ix,v,4*4*NB).reshape(4,4,NB)
def arr(S): return {k:(np.array(v,np.float32) if isinstance(v[0],(float,np.floating)) and k not in('level','px') else np.array(v)) for k,v in S.items()}
np.savez_compressed(W+'e2_%02d.npz'%a,**arr(UP)); np.savez_compressed(W+'o2_%02d.npz'%a,**arr(OP)); np.savez_compressed(W+'pool_%02d.npz'%a,p=pool.astype(np.float32)); print(a,z,dict(c),round(time.time()-t0,1),'s')
