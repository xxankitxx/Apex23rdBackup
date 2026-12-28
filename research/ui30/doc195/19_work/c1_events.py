"""One pass over some days: every UP break (and every DOWN break, traded in the opposite option), its results and its controls. Prints counts only.
   py c1_events.py FROM TO      -> ev_FROM.pkl
Every logged UP break is kept, with flags: sp180 = one per option in 180 s (the main set), sp600 = one per option in 600 s, doc = one of the document's 15,509."""
from core import *
import pickle
a,z=int(sys.argv[1]),int(sys.argv[2]); t0=time.time(); T=[]; O2=[]; c=collections.Counter(); base=[]
DOC={(r[0],r[1],int(r[2])) for r in pickle.load(open(W+'b1_rows.pkl','rb')) if r[5]=='UP'}
for day in strike_days()[a:z]:
    w=Week(day); exp=w.expiry==day; C={}; raw=up_events(day,w); byk=collections.defaultdict(list); s_all=np.arange(w.N)
    for x in raw: byk[x[1]].append(x[0])
    f1={(x[0],x[1]) for x in spaced(raw)}; f6={(x[0],x[1]) for x in spaced(raw,600)}
    with np.load(PX+day+'.npz') as f: ks=list(map(str,f['keys'])); ark=set(ks); spot=f['a'][ks.index('NIFTY|SPOT'),900:900+w.N,0].astype(float)
    def cd(k):
        if k in C: return C[k]
        b,ak,m,age=w.q(k); R,G=outcomes(b,ak,m,age,day); mv=move(m,age,60); m5=move(m,age,300)
        win=(s_all>=FIRST-1)&(s_all<=LAST-1)&np.isfinite(mv)&np.isfinite(R).all(0); el=np.flatnonzero(win&~recent(byk.get(k,[]),w.N))
        o=el[np.argsort(mv[el],kind='stable')]; V=np.vstack([R[:,o],G[:,o]]); cs=np.concatenate([np.zeros((6,1)),np.cumsum(V,axis=1)],axis=1)
        C[k]=(b,ak,m,age,R,G,mv,m5,win,o,mv[o],V,cs); return C[k]
    def look(k,d):
        """results and controls of a purchase decided in second d of option k"""
        b,ak,m,age,R,G,mv,m5,win,o,mo,V,cs=cd(k)
        if not (FIRST-1<=d<=LAST-1) or not win[d]: return None
        x=mv[d]; tol=max(.2,.1*abs(x)); p,q=np.searchsorted(mo,x-tol,'left'),np.searchsorted(mo,x+tol,'right'); n=q-p; nan6=(np.nan,)*6
        A=tuple((cs[:,q]-cs[:,p])/n) if n>=30 else nan6
        def part(sel): return (int(sel.sum()),tuple(V[:3,p:q][:,sel].mean(1)) if sel.sum()>=30 else nan6[:3])
        x5=m5[d]; B=part(np.abs(m5[o[p:q]]-x5)<=max(.5,.2*abs(x5))) if np.isfinite(x5) else (0,nan6[:3]); Q=part(np.abs(o[p:q]-d)<=2700)
        return dict(res=tuple(R[:,d]),mid=tuple(G[:,d]),mv=mv[d],mv5=x5,nA=int(n),A=A[:3],AG=A[3:],nB=B[0],B=B[1],nC=Q[0],C=Q[1],ask=ak[d+1],spread=100*(ak[d+1]/b[d+1]-1))
    for ev,store,down in ((raw,T,0),(spaced(up_events(day,w,'DOWN')),O2,1)):
        for i,k,lev,names,px in ev:
            t='down ' if down else 'up '; c[t+'all']+=1
            kk=k if not down else (k[:-2]+('CE' if k.endswith('PE') else 'PE'))
            if i<0 or i>=w.N-700: c[t+'late']+=1; continue
            r=look(kk,i)
            if r is None: c[t+'outside window or no quote']+=1; continue
            r.update(day=day,exp=exp,i=i,key=k,traded=kk,level=lev,names=names,px=px,down=down,ark=k in ark,sp180=(i,k) in f1,sp600=(i,k) in f6,doc=(day,k,i+w.t0) in DOC,spot=spot[i])
            if not down:
                b,ak,m,age=w.q(k); r['over']=100*(r['ask']/lev-1); r['stay']=bool((m[i+1:i+61]>lev).all()); r['at60']=bool(m[i+60]>lev); r['back_s']=0 if r['stay'] else int(np.argmax(m[i+1:i+61]<=lev))+1
                q=look(k,i+60); r['L']=q
                if q is None: c['no second look']+=1
            store.append(r); c[t+'kept']+=1; c['main set']+=(not down) and r['sp180']
    for k,v in C.items():
        if k in byk: base.append((day,k,exp,len(v[9]),*v[11][:3].mean(1),*v[11][3:].mean(1)))
pickle.dump((T,O2,base),open(W+'ev_%02d.pkl'%a,'wb')); print(a,z,dict(c),round(time.time()-t0,1),'s')
