from lib import *
import csv,time
t0=time.time(); rng=np.random.default_rng(22); DR=300; NS=200; OUT=open('rules_day.csv','w',newline=''); w=csv.writer(OUT); w.writerow('idea,setting,book,day,old_day_pct,new_day_pct,changed_trades'.split(','))
pr=[dd(tuple(PAIR),d) for d in DAYS]; key=lambda t:(t['a'],t['rr'],t['strike']); PK=[{key(t) for t in tr(tuple(PAIR),d)} for d in DAYS]
SETS={'a FOUR 2 books':(FOUR,2),'b FAM 2 books':(FAM,2),'c FAM 1 book':(FAM,1)}
@functools.lru_cache(None)
def chg(pool,i): return len({key(t) for t in tr(pool,DAYS[i])}^PK[i])
def res(pool,ch):  # ch draws x days x k -> draws x days x 3 (trade, lost)
    o=np.zeros(ch.shape[:2]+(3,)); c=np.zeros(ch.shape[:2])
    for i in range(ch.shape[1]):
        u,inv=np.unique(np.sort(ch[:,i],1),axis=0,return_inverse=True); inv=inv.ravel()
        P=[tuple(pool[j] for j in x) for x in u]; o[:,i]=np.array([dd(p,DAYS[i]) for p in P])[inv]; c[:,i]=np.array([chg(p,i) for p in P])[inv]
    return o,c
def choose(kind,R,A,k,draws,rg):
    if kind=='1 HEDGE': return drawP(adahedge(R,A),rg,draws,k)
    if kind=='3 FIXED SHARE': return drawP(fixedshare(R,A),rg,draws,k)
    if kind=='2 THOMPSON': return thompson(R,A,rg,draws,k=k)
    if kind=='0 COIN TOSS': return drawP(A/A.sum(1,keepdims=True),rg,draws,k)
def stay(R,A,th,start=0):
    h=start; out=[]
    for i in range(len(R)):
        out.append(h); 
        if i+1<len(R):
            best=None
            for j in range(R.shape[1]):
                if j==h: continue
                m=A[:i+1,j]&A[:i+1,h]; n=m.sum()
                if n<10 or not A[i+1,j]: continue
                z=R[:i+1][m,j]-R[:i+1][m,h]; t=z.mean()/(z.std(ddof=1)/n**.5+1e-9)
                if t>=th and (best is None or t>best[0]): best=(t,j)
            if best: h=best[1]
    return np.array(out)
odd=[i for i in range(ND) if i in I30][::2]; even=I30[1::2]; EV={'last30':I30,'odd':odd,'even':even,'early16':I16,'all46':list(range(ND))}
p=np.array(pr)[None]; print('PAIR'); [print('  ',n,score(p,ix)) for n,ix in EV.items() if n in('last30','early16','all46')]
for b in FOUR: x=np.array([dd((b,),d) for d in DAYS])[None]; print(b,[score(x,EV[n]) for n in('last30','early16')])
for sn,(pool,k) in SETS.items():
    R=mat(pool); A=np.array([awake(pool,i) for i in range(ND)])
    for kind in('0 COIN TOSS','1 HEDGE','2 THOMPSON','3 FIXED SHARE'):
        ch=choose(kind,R,A,k,DR,rng); o,c=res(pool,ch); print(f'\n{kind} | {sn}'); [print('  ',n,score(o,ix)) for n,ix in EV.items()]
        z=o[:,:,0].mean(0); d=z-p[0,:,0]; print('   gain on pair last30',d[I30].mean().round(2),boot(d[I30]),'without best day',round((d[I30].sum()-d[I30].max())/29,2),'early16',d[I16].mean().round(2),boot(d[I16]))
        if kind[0]!='0':
            print('   gain on coin toss last30',(z-U)[I30].mean().round(2),boot((z-U)[I30]),'early16',(z-U)[I16].mean().round(2),'all',(z-U).mean().round(2),boot(z-U))
            fr=np.bincount(ch[:,I30].ravel(),minlength=len(pool))/ch[:,I30].size; print('   money went to',[(pool[j],round(fr[j]*100)) for j in np.argsort(-fr)[:6]], 'books changed per day',round((np.sort(ch,2)[:,1:]!=np.sort(ch,2)[:,:-1]).any(2).mean(),2))
            s=[]
            for _ in range(NS): q=rng.permutation(ND); s.append(res(pool,choose(kind,R[q],A[q],k,20,rng)[:,np.argsort(q)])[0][:,:,0].mean())
            print('   shuffled days, all46:',np.mean(s).round(2),'range',np.percentile(s,[5,95]).round(2),'share as good as the real order',round(np.mean(np.array(s)>=z.mean()),2))
        else: U=z
        for i,d_ in enumerate(DAYS): w.writerow([kind,sn,'FOUR' if pool is FOUR else 'FAM',d_,round(pr[i][0],3),round(z[i],3),round(c[:,i].mean(),1)])
    print(round(time.time()-t0),'s',flush=True)
R=mat(FAM); A=np.array([awake(FAM,i) for i in range(ND)])
for sn,th in(('a t1.0',1.),('b t1.64',1.64),('c t2.33',2.33)):
    h=stay(R,A,th); o,c=res(FAM,h[None,:,None]); d=o[0,:,0]-R[:,0]; print('\n8 STAY UNLESS PROVEN',sn,[(DAYS[i],FAM[h[i]]) for i in range(ND) if i==0 or h[i]!=h[i-1]]); [print('  ',n,score(o,ix)) for n,ix in EV.items()]
    print('   gain on staying with apex_edge last30',d[I30].mean().round(2),boot(d[I30]),'early16',d[I16].mean().round(2))
    s=[]
    for _ in range(NS): q=rng.permutation(ND); hh=stay(R[q],A[q],th); s.append(R[q][np.arange(ND),hh].mean())
    print('   shuffled days all46',np.mean(s).round(2),np.percentile(s,[5,95]).round(2),'real',o[0,:,0].mean().round(2))
    for i,d_ in enumerate(DAYS): w.writerow(['8 STAY UNLESS PROVEN',sn,'FAM',d_,round(R[i,0],3),round(o[0,i,0],3),int(c[0,i])])
OUT.close()
