"""Two earlier years on one-minute option bars. Design in design_before_results.txt.   py y1_years.py FROM TO exp|ord -> y_KIND_FROM.npy"""
from hdr import *
import sqlite3
a,z=int(sys.argv[1]),int(sys.argv[2]); t0=time.time(); con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True); NB=375; EXPI=dict(con.execute("select day,expiry from expiries"))
mode=sys.argv[3]; days=[d for d in sorted(EXPI) if '2024-11-14'<=d<='2026-10-16' and (EXPI[d]==d)==(mode=='exp')]; Q="select ts,o,h,l,c from bars where kind=? and expiry=? and strike=? and right=? and interval='1minute' and ts between ? and ?"; out=[]; c=collections.Counter()
def arr(rows):
    x=np.full((NB,4),np.nan)
    for ts,*v in rows:
        m=int(ts[11:13])*60+int(ts[14:16])-555
        if 0<=m<NB: x[m]=v
    return x
for di,day in enumerate(days[a:z],a):
    sp=arr(con.execute(Q,('spot','',0,'',day+' 09:15',day+' 15:30')))[:,3]
    if np.isfinite(sp).sum()<300: c['no index']+=1; continue
    e=EXPI[day]; ex=e==day; c['days']+=1; c['expiry days']+=ex; lo,hi=np.nanmin(sp)-150,np.nanmax(sp)+150
    for K in range(int(np.ceil(lo/50)*50),int(hi)+1,50):
        near=np.abs(sp-K)<=150
        for ce,rt in ((1,'call'),(0,'put')):
            x=arr(con.execute(Q,('opt',e,float(K),rt,day+' 09:15',day+' 15:30'))); O,H,L,C=x.T
            if np.isfinite(C).sum()<200: continue
            mv=np.full(NB,np.nan); mv[1:]=100*(C[1:]/C[:-1]-1); done=set(); br=[]; piv=[]; dh=np.nan; dt=0; orh=np.nanmax(H[:15]) if np.isfinite(H[:15]).any() else np.nan
            h=H.tolist(); cl=C.tolist(); dhr=None
            for m in range(1,NB):                                                    # lines known at the end of minute m-1
                if m>=5:
                    q=m-3; v=h[q]
                    if v>h[q-2] and v>h[q-1] and v>h[q+1] and v>h[q+2]: piv=(piv+[(round(v,2),q)])[-6:]
                v=h[m-1]
                if v==v and not (v<=dh): dh,dt,dhr=v,m-1,round(v,2)
                p=cl[m]; l=cl[m-1]
                if not (p>l): continue
                hit=[v for v,q in piv if l<=v*1.01<p and m-q>=5 and v not in done]
                if l<=dh*1.01<p and m-dt>=5 and dhr not in done: hit.append(dhr)
                if m>=15 and l<=orh*1.01<p and round(orh,2) not in done: hit.append(round(orh,2))
                if hit: done.update(hit); br.append((m,min(hit)))
            if not br: continue
            bm=np.zeros(NB,bool)
            for m,_ in br: bm[m:m+4]=True
            def fut(s,h): return 100*(O[s+1+h]/O[s+1]-1) if s+1+h<NB else np.nan        # decision at the end of minute s
            F=np.full((2,NB),np.nan)
            for i,h in enumerate((3,10)): F[i,:NB-1-h]=100*(O[1+h:]/O[1:NB-h]-1)
            okm=np.isfinite(mv)&np.isfinite(F).all(0)&(np.nan_to_num(C)>=5); okm[:4]=False; okm[360:]=False; el=np.flatnonzero(okm&~bm); last=-9
            for m,v in br:
                if m-last<3: continue
                last=m
                if not near[m]: c['far from the money']+=1; continue
                for kind,s in ((0,m),(1,m+1)):
                    if s>=NB-12 or not okm[s]: continue
                    if kind and not (L[s]>v): continue
                    j=el[(np.abs(mv[el]-mv[s])<=max(.2,.1*abs(mv[s])))&(el>=s+11)]; N=F[:,j[0]] if len(j) else (np.nan,np.nan); out.append((di,ex,ce,kind,m,F[0,s],F[1,s],N[0],N[1],C[s]))
np.save(W+sys.argv[4]+'_%s_%03d.npy'%(mode,a),np.array(out,np.float32)); print(a,z,len(days),dict(c),'purchases',len(out),round(time.time()-t0,1),'s, processor',round(time.process_time(),1))
