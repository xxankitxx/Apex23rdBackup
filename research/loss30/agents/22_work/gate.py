import sys
from lib import *
import csv
MODE=sys.argv[1]; r0=np.random.default_rng(9); NC=300
def feats(T):
    """T: book day a z s(1 call,0 put) c st(straight). Only trades closed at least one second before a are used."""
    T=T.sort_values(['day','a','book'],kind='stable').reset_index(drop=True); T['pr']=0.;T['ps']=0.;T['l2']=0.;T['m10']=0.;T['tod']=0.;T['first']=1.;T['sl']=0.; T['w']=.5;T['o']=.5;T['w60']=.5;T['o60']=.5;T['hs']=0.;T['ho']=0.;T['clear']=False
    V={k:T[k].values.copy() for k in T.columns}; H={}
    for d,ix in T.groupby('day',sort=True).indices.items():
        a,z,s,c,b=(V[k][ix] for k in('a','z','s','c','book'))
        for n,j in enumerate(ix):
            dn=z<a[n]-1; h=H.get(b[n],[])+[(c[q],V['st'][ix[q]],s[q]) for q in np.where((b==b[n])&dn)[0]]; td=c[(b==b[n])&dn]
            if h: V['pr'][j]=np.clip(h[-1][0],-20,20); V['ps'][j]=float(h[-1][1]); V['l2'][j]=float(len(h)>1 and h[-1][0]<=0 and h[-2][0]<=0); V['m10'][j]=np.mean([np.clip(x[0],-30,30) for x in h[-10:]]); V['sl'][j]=float(h[-1][0]<=0 and h[-1][2]==s[n] and len(td)>0)
            V['tod'][j]=np.clip(td.sum(),-40,40); V['first'][j]=float(len(td)==0)
            me=s==s[n]; W=lambda m:((c[m]>0).sum()+1,(c[m]<=0).sum()+1); x,y=W(dn&me),W(dn&~me); V['w'][j]=x[0]/sum(x); V['o'][j]=y[0]/sum(y); r=dn&(z>=a[n]-3600); u,v=W(r&me),W(r&~me); V['w60'][j]=u[0]/sum(u); V['o60'][j]=v[0]/sum(v)
            p,q=V['w'][j],V['o'][j]; V['clear'][j]=(q-p)/np.sqrt(p*(1-p)/(sum(x)+1)+q*(1-q)/(sum(y)+1))>1.28
            op=(a<a[n]-1)&(z>=a[n]-1)&(b!=b[n]); V['hs'][j]=(op&me).sum(); V['ho'][j]=(op&~me).sum()
        for j in ix: H.setdefault(V['book'][j],[]).append((V['c'][j],V['st'][j],V['s'][j]))
    for k in V: T[k]=V[k]
    return T
if MODE=='live':
    T=pd.DataFrame([dict(book=b,day=d,a=t['a'],z=t['z'],s=int(t['rr']=='CE'),c=t['cost'],st=t.get('how','')=='STRAIGHT' if 'how' in t else t['cost']<=-8) for b in FAM for d in DAYS for t in L.legs(b,d)]); ds=DAYS
    POOLS={'PAIR':PAIR,'FOUR':FOUR,'FAM':FAM}; EV={'last30':I30,'odd':I30[::2],'even':I30[1::2],'early16':I16}
else:
    Q,_=pickle.load(open('two.pkl','rb')); T=pd.DataFrame([(b,)+tuple(x) for b,v in Q.items() for x in v],columns='book day a z s c'.split()); T=T[T.s.notna()&(T.day<'2026-10-17')]
    T=T.sort_values(['book','day','a']); nx=T.groupby(['book','day']).a.shift(-1); T['z']=T.z.astype(float).fillna(np.minimum(T.a+900,nx.fillna(1e9))); T['s']=(T.s=='CE').astype(int); T['st']=T.c<=-8; ds=sorted(T.day.unique()); n=len(ds)
    THREE=['apex_edge','orb_right','c20_9y']; POOLS={'PAIR':PAIR,'FOUR':THREE,'FAM':sorted(T.book.unique())}; EV={'all':list(range(n)),'odd':list(range(0,n,2)),'even':list(range(1,n,2)),'first':list(range(n//2)),'second':list(range(n//2,n))}
T=feats(T); T['min']=T.a/60; FT='pr ps l2 m10 tod first w o hs ho min sl'.split(); T['pred']=0.
X=T[FT].values.astype(float); y=np.clip(T.c.values,-40,40); dv=T.day.values
for d in ds:
    tr_=dv<d; te=dv==d
    if tr_.sum()<200: T.loc[te,'pred']=1.; continue
    m,sd=X[tr_].mean(0),X[tr_].std(0)+1e-9; Z=(X[tr_]-m)/sd; ym=y[tr_].mean(); B=np.linalg.solve(Z.T@Z+10*np.eye(len(FT)),Z.T@(y[tr_]-ym)); T.loc[te,'pred']=ym+((X[te]-m)/sd)@B
print('last weights',dict(zip(FT,B.round(2))),'mean',round(ym,2)); from scipy.stats import spearmanr
q=T[dv>ds[len(ds)//6]]; print('does the prediction rank trades? all',np.round(spearmanr(q.pred,q.c),3),'FOUR',np.round(spearmanr(*q[q.book.isin(FOUR)][['pred','c']].values.T),3)); q=q.assign(b=pd.qcut(q.pred,5,labels=False)); print(q.groupby('b').c.agg(['size','mean',lambda v:(v<=0).mean()]).round(2).T.to_string())
REC=T.to_dict('records'); BYD={p:{} for p in POOLS}
for p,B_ in POOLS.items():
    pos={b:i for i,b in enumerate(B_)}
    for d in ds: BYD[p][d]=[]
    for r in REC:
        if r['book'] in pos: BYD[p][r['day']].append(r)
    for d in ds: BYD[p][d].sort(key=lambda r:(r['a'],pos[r['book']]))
def walk(p,f):
    """f(r,today)->take? returns per day (pct,n,lost) and trades, refusals offered while free"""
    out=[];TR=[];off=ref=0
    for d in ds:
        free=-1;m=1.;t=[]
        for r in BYD[p][d]:
            if r['a']<free: continue
            off+=1
            if not f(r,t): ref+=1; continue
            t.append(r); free=r['z']; m*=1+r['c']/100
        out.append(((m-1)*100,len(t),sum(x['c']<=0 for x in t))); TR.append(t)
    return np.array(out),TR,ref/max(1,off)
W=[]; ident=lambda r:(r['book'],r['a'])
def report(idea,setting,p,f):
    o,TR,_=BASE[p]; n,T2,rate=walk(p,f); z=n[:,0]-o[:,0]; k=np.array([len({ident(r) for r in a}^{ident(r) for r in b}) for a,b in zip(TR,T2)])
    gone=[r for a,b in zip(TR,T2) for r in a if ident(r) not in {ident(x) for x in b}]; new=[r for a,b in zip(TR,T2) for r in b if ident(r) not in {ident(x) for x in a}]
    s=[]
    for _ in range(NC): q=r0.random; s.append(walk(p,lambda r,t:q()>=rate)[0][:,0]) if rate>0 else None
    s=np.array(s); first=next(iter(EV)); ix=EV[first]
    print(f"{idea} | {setting} | {p}: "+' '.join(f"{e} day {o[i,0].mean():+.2f}->{n[i,0].mean():+.2f}, lost {int(o[i,2].sum())}/{int(o[i,1].sum())}->{int(n[i,2].sum())}/{int(n[i,1].sum())}, losing days {int((o[i,0]<0).sum())}->{int((n[i,0]<0).sum())};" for e,i in EV.items()))
    print(f"     gain range {boot(z[ix])}, without best day {(z[ix].sum()-z[ix].max())/(len(ix)-1):+.2f}, changed {k[ix].sum()} trades on {(k[ix]>0).sum()} days | gone {len(gone)}: lost {sum(r['c']<=0 for r in gone)}, won {sum(r['c']>0 for r in gone)}, avg {np.mean([r['c'] for r in gone] or [0]):+.2f} | new {len(new)}, avg {np.mean([r['c'] for r in new] or [0]):+.2f} | random drop of the same share does as well {np.mean(s[:,ix].mean(1)>=n[ix,0].mean()) if len(s) else 1:.2f}",flush=True)
    for i,d in enumerate(ds): W.append((idea,setting,p,d,round(o[i,0],3),round(n[i,0],3),int(k[i])))
BASE={p:walk(p,lambda r,t:True) for p in POOLS}
if len(sys.argv)<3:
    for p in POOLS: report('4 LEARNED GATE','pred>0',p,lambda r,t:r['pred']>0)
    for p in('PAIR','FOUR'):
        bad=lambda t:bool(t) and t[0]['c']<=0 and t[0]['st'] and True
        report('6 FIRST TRADE','a stop',p,lambda r,t:not bad(t)); report('6 FIRST TRADE','b other books',p,lambda r,t:not bad(t) or r['book']!=t[0]['book']); report('6 FIRST TRADE','c other side',p,lambda r,t:not bad(t) or r['s']!=t[0]['s'])
        report('7 LOSING SIDE','a today',p,lambda r,t:r['w']>=r['o']); report('7 LOSING SIDE','b last 60 min',p,lambda r,t:r['w60']>=r['o60']); report('7 LOSING SIDE','c clear gap today',p,lambda r,t:not r['clear'])
# 5 win stay, lose shift
def wsls(p,order,rule,rate=None):
    h=0;run=0;out=[];TR=[];mv=0;nt=0
    for d in ds:
        free=-1;m=1.;t=[]
        while MODE=='live' and not (FIRST[order[h]]<IX[d] or FIRST[order[h]]<=S0): h=(h+1)%len(order)   # a book that does not exist yet is skipped
        for r in BYD[p][d]:
            if r['a']<free or r['book']!=order[h]: continue
            t.append(r);free=r['z'];m*=1+r['c']/100;nt+=1;ls=r['c']<=0;run=run+1 if ls else 0
            go=(r0.random()<rate) if rate is not None else (ls if rule=='a any loss' else ls and r['st'] if rule=='b straight loss' else run>=2)
            if go:
                h=(h+1)%len(order);run=0;mv+=1
                while MODE=='live' and not (FIRST[order[h]]<IX[d] or FIRST[order[h]]<=S0): h=(h+1)%len(order)
        out.append(((m-1)*100,len(t),sum(x['c']<=0 for x in t)));TR.append(t)
    return np.array(out),mv/max(1,nt),TR
p='FOUR'; P=BASE['PAIR'][0]; PT=BASE['PAIR'][1]; ORD=list(itertools.permutations(POOLS[p])); print('pair',{e:P[i,0].mean().round(2) for e,i in EV.items()})
for b in POOLS[p]:
    x=np.array([((np.prod([1+r['c']/100 for r in BYD[p][d] if r['book']==b])-1)*100) for d in ds]); print('alone',b,{e:x[i].mean().round(2) for e,i in EV.items()})
for rule in('a any loss','b straight loss','c two losses'):
    R=[wsls(p,o,rule) for o in ORD]; A=np.array([r[0] for r in R]); rate=np.mean([r[1] for r in R]); C=np.array([wsls(p,ORD[i%len(ORD)],rule,rate)[0] for i in range(240 if MODE=='live' else 48)]); z=A[:,:,0].mean(0)
    print('5 WIN-STAY LOSE-SHIFT',rule,'moves/trade',round(rate,2),{e:(A[:,i,0].mean().round(2),'losing days',round((A[:,i,0]<0).sum(1).mean(),1),'lost/trades',int(A[:,i,2].sum(1).mean()),int(A[:,i,1].sum(1).mean()),'random moves',C[:,i,0].mean().round(2)) for e,i in EV.items()},'on pair',boot((z-P[:,0])[next(iter(EV.values()))]),'on random moves',(z-C[:,:,0].mean(0)).mean().round(2),boot((z-C[:,:,0].mean(0))),flush=True)
    ch=np.mean([[len({ident(r) for r in a}^{ident(r) for r in b}) for a,b in zip(PT,r[2])] for r in R],0)
    for i,d in enumerate(ds): W.append(('5 WIN-STAY LOSE-SHIFT',rule,'FOUR',d,round(P[i,0],3),round(z[i],3),round(ch[i],1)))
pd.DataFrame(W,columns='idea setting book day old_day_pct new_day_pct changed_trades'.split()).to_csv(f'rules_gate_{MODE}{"5" if len(sys.argv)>2 else ""}.csv',index=False)
