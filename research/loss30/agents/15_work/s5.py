from lib import *
import json,sys
BK=['apex_edge','orb_right','c20_9y','ts_c20_9y','noise_brk','random_entry']; ds=L.ALL; rng=np.random.default_rng(3); H={}
part=sys.argv[1]
if part=='prep':
    import pickle; O={}
    for d in ds:
        D=L.B.day(d)
        for b in BK:
            for r in L.legs(b,d):
                ks=sorted(k for k in D.ix if k.endswith(f"|{int(r['strike'])}|{r['rr']}") and '|OPT|' in k)
                if b!='orb_right': k0=f"NIFTY|OPT|{r['expiry']}|{int(r['strike'])}|{r['rr']}"; k0=k0 if k0 in D.ix else None
                else: k0=ks[0] if ks else None
                if k0 is None: continue
                k=D.ix[k0]; a,z=r['a'],min(r['z'],L.B.N-3); paid=r.get('ask') or float(D.ask[k,a])
                if not paid>0: continue
                O.setdefault((b,d),[]).append(dict(book=b,day=d,key=k0,a=a,z=z,cost=r['cost'],ask=paid,sale=paid*(1+(r['cost']+.3)/100),bidp=D.bid[k,a:z+1].copy(),askp=D.ask[k,a:min(z,a+75)+1].copy(),peak=r.get('peak_bid')))
    pickle.dump(O,open('legs.pkl','wb')); print(len(O),sum(map(len,O.values()))); sys.exit()
O=pd.read_pickle('legs.pkl')
def walk(pool,d,legs=None,ref=None):
    S=sorted([(r['a'],n,i,r) for n,b in enumerate(pool) for i,r in enumerate((legs or O).get((b,d),[]))],key=lambda x:x[:3]); free=-1; T=[]; last={}
    for a,n,i,r in S:
        if a<free: continue
        if ref and ref(r,last): continue
        T.append(r); free=r['z']; last[r['key']]=r
    return T
def day(T): return (np.prod([1+t['cost']/100 for t in T])-1)*100
def join(x):
    J={}
    for (b,d),v in O.items():
        for r in v:
            bp,ap=r['bidp'],r['askp']; m=min(60,len(ap)-2,len(bp)-3)
            if m<1: continue
            w=np.flatnonzero(bp[1:m+1]>=r['ask']*(1+x/100))
            if not len(w): continue
            j=int(w[0])+2; p=float(ap[j]) if j<len(ap) else 0
            if p>0: J.setdefault((b,d),[]).append(dict(r,a=r['a']+j,ask=p,cost=(r['sale']/p-1)*100-.3,o=r))
    for v in J.values(): v.sort(key=lambda r:r['a'])
    return J
def dearer(M,cheap=False):
    def f(r,last):
        q=last.get(r['key'])
        if q is None or r['a']-q['z']>M*60: return False
        return (r['ask']<=q['sale']) if cheap else (r['ask']>q['sale'])
    return f
def stall(pool,d,M,trig=None):
    S=sorted([(r['a'],n,r) for n,b in enumerate(pool) for r in O.get((b,d),[])],key=lambda x:x[:2]); X=S if trig is None else sorted([(r['a'],9,r) for r in O.get((trig,d),[])],key=lambda x:x[:2]); T=[]; i=0; cur=None; sw=0; free=-1
    ev=sorted(S+([] if trig is None else X),key=lambda x:x[:2])
    for a,n,r in ev:
        if a>=free:
            if trig is None or n!=9: T.append(r); cur=r; free=r['z']
            continue
        if trig is not None and n!=9: continue
        o=a-cur['a']
        if o>=M*60 and o<len(cur['bidp']) and r['key']!=cur['key']:
            b=float(cur['bidp'][o])
            if b>0 and abs(b/cur['ask']-1)<=.03: T[-1]=dict(cur,z=a,cost=(b/cur['ask']-1)*100-.3); T.append(r); cur=r; free=r['z']; sw+=1
    return T,sw
rows=[]
def judge(idea,setting,name,new,old,rand=True):
    a=np.array([day(old[d]) for d in ds]); b=np.array([day(new[d]) for d in ds]); z=b-a; id_=lambda t:(t['book'],t['key'],t['sale'],round(t['cost'],3)); oid=lambda t:(t['book'],t['key'],round(t['sale'],4))
    ch=[]; sav=wl=0
    for i,d in enumerate(ds):
        p={id_(t) for t in old[d]}; q={id_(t) for t in new[d]}; ch.append(len(p^q)); nw={oid(t):t['cost'] for t in new[d]}
        for t in old[d]:
            c=nw.get(oid(t),0.); sav+=t['cost']<=0 and c>=0; wl+=t['cost']>0 and c<=0
        rows.append((idea,setting,name,d,round(a[i],3),round(b[i],3),ch[-1]))
    n=len(ds)-30; y=z[n:]; e=z[:n]; N=[t for d in ds[n:] for t in new[d]]; Ol=[t for d in ds[n:] for t in old[d]]; c=np.array([t['cost'] for t in N]); co=np.array([t['cost'] for t in Ol]); drop=len(Ol)-len(N); luck=None
    if rand and drop>0:
        R=[]; idx=[(i,t['cost']) for i,d in enumerate(ds[n:]) for t in old[d]]; I=np.array([i for i,_ in idx]); V=np.log1p(np.array([v for _,v in idx])/100)
        for _ in range(2000):
            k=np.ones(len(V),bool); k[rng.choice(len(V),drop,False)]=False; R.append(((np.exp(np.bincount(I[k],V[k],30))-1)*100).mean())
        luck=round((np.array(R)>=b[n:].mean()).mean(),2)
    print(f"{idea} {setting:8s} {name:12s} lost {(co<=0).sum()}/{len(co)}->{(c<=0).sum()}/{len(c)} avg {co.mean():+.2f}->{c.mean():+.2f} losing days {(a[n:]<0).sum()}->{(b[n:]<0).sum()} day {a[n:].mean():+.2f}->{b[n:].mean():+.2f} gain {y.mean():+.2f} odd {y[::2].mean():+.2f} even {y[1::2].mean():+.2f} nobest {(y.sum()-y.max())/29:+.2f} early {e.mean():+.2f} | changed {sum(ch[n:])} on {sum(x>0 for x in ch[n:])}d; all days: losers saved {sav} winners lost {wl}; random drop as good {luck}")
P={'pair':['apex_edge','orb_right'],'four':['ts_c20_9y','orb_right','apex_edge','noise_brk'],'c20_9y':['c20_9y'],'random':['random_entry']}
base={k:{d:walk(p,d) for d in ds} for k,p in P.items()}
for x in (0,1,2):
    J=join(x)
    for k,p in P.items(): judge('I1',f'+{x}%',k,{d:walk(p,d,J) for d in ds},base[k])
for M in (5,15,30):
    for k,p in P.items():
        judge('I2',f'{M}min',k,{d:walk(p,d,None,dearer(M)) for d in ds},base[k]); judge('I2ctl',f'{M}cheap',k,{d:walk(p,d,None,dearer(M,True)) for d in ds},base[k])
for M in (5,10,15):
    for k in ('pair','four'): judge('I3',f'{M}min',k,{d:stall(P[k],d,M)[0] for d in ds},base[k],False); judge('I3ctl',f'{M}rnd',k,{d:stall(P[k],d,M,'random_entry')[0] for d in ds},base[k],False)
# I2 on the accounts as they traded
A=pd.read_pickle('A.pkl'); A['a']=A.t_in; A['z']=A.t_out; A['sale']=A.ask*(1+(A.cost+.3)/100)
print('\nI2 on real account trades: re-buys of the same contract within M minutes of the own sale, dearer / cheaper')
for a,g in A.groupby('book'):
    if len(g)<100: continue
    old={d:[] for d in ds}
    for r in g.sort_values('t_in')[['book','day','key','a','z','cost','ask','sale']].to_dict('records'): old[r['day']].append(r)
    o=[]
    for M in (5,15,30):
        for ch in (False,True):
            f=dearer(M,ch); re=[]; new={}
            for d in ds:
                last={}; new[d]=[]
                for r in old[d]:
                    if f(r,last): re.append(r['cost'])
                    else: new[d].append(r)
                    last[r['key']]=r
            o.append(f"{M}{'c' if ch else 'd'} {sum(x<=0 for x in re)}/{len(re)} {np.mean(re) if re else 0:+.2f}")
            if not ch:
                for d in ds: rows.append(('I2',f'{M}min','real '+a,d,round(day(old[d]),3),round(day(new[d]),3),len(old[d])-len(new[d])))
    print(a,'| '.join(o))
# two years: pair, I2
R=[]
for l in open('D:/ApexOptions/research/live23dec/M/out2/hist.jsonl',encoding='utf-8'):
    r=json.loads(l)
    if 'skip' in r or r['day']>='2026-10-17': continue
    S=sorted([(q['i'],p,q) for p,b in enumerate(('apex_edge','spot_orb45')) for q in r[b+':path']],key=lambda x:x[:2]); R.append((r['day'],S))
def two(S,M,cheap):
    free=-1; last={}; out=[]; ref=[]
    for i,p,q in S:
        if i<free: continue
        k=(q['rr'],q['K']); l=last.get(k)
        if M and l and i-l[0]<=M*60 and ((q['e']<=l[1]) if cheap else (q['e']>l[1])): ref.append(q['ret']-.51); continue
        out.append(q['ret']-.51); free=q['o']; last[k]=(q['o'],q['x'])
    return (np.prod([1+c/100 for c in out])-1)*100,ref
b=np.array([two(S,0,0)[0] for _,S in R]); print('\nTWO YEARS pair days',len(R),'day mean %.2f'%b.mean())
for M in (5,15,30):
    for ch in (False,True):
        W=[two(S,M,ch) for _,S in R]; n=np.array([w[0] for w in W]); z=n-b; f=[c for w in W for c in w[1]]; h=len(z)//2; print(M,'cheaper' if ch else 'dearer','refused',len(f),'lost',sum(c<=0 for c in f),'avg %.2f'%(np.mean(f) if f else 0),'day gain %+.3f halves %+.3f %+.3f'%(z.mean(),z[:h].mean(),z[h:].mean()))
        if not ch: rows+= [('I2',f'{M}min','two-year pair',d,round(x,3),round(y,3),len(w[1])) for (d,_),x,y,w in zip(R,b,n,W)]
pd.DataFrame(rows,columns='idea setting book day old_day_pct new_day_pct changed_trades'.split()).to_csv('rules.csv',index=False); print(len(rows))
