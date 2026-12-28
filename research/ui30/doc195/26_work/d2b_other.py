"""Agent 26 on agent 04, section 3: the losses split by another route. Black formula on the forward taken from call and put prices of the same
strike (put-call parity) in the same second, so the part that is only the forward moving away from the Nifty print is seen by itself.
Both orders: Nifty first (agent 04's order) and Nifty last; the truth lies between. Checkpoints, 45 s a run."""
from c import *
import json,time,datetime as dt
t0=time.time(); F=W+'split_other.json'; out=json.load(open(F)) if os.path.exists(F) else {}
N=lambda x:.5*math.erfc(-x/math.sqrt(2)); RT=.065
def bl(f,K,T,v,cp):
    if v*math.sqrt(T)<1e-9: return max(cp*(f-K),0)*math.exp(-RT*T)
    s=v*math.sqrt(T); a=math.log(f/K)/s+s/2; return math.exp(-RT*T)*cp*(f*N(cp*a)-K*N(cp*(a-s)))
def iv(p,f,K,T,cp):
    lo,hi=.005,3.
    if not bl(f,K,T,lo,cp)<p<bl(f,K,T,hi,cp): return None
    for _ in range(50):
        m=(lo+hi)/2; lo,hi=(m,hi) if bl(f,K,T,m,cp)<p else (lo,m)
    return (lo+hi)/2
T=[t for t in load() if t.acct]; D={}
for n,t in enumerate(T): t.n=n; D.setdefault(t.day,[]).append(t)
for day in sorted(D):
    if day in out: continue
    if time.time()-t0>45: print('stopped before',day); break
    with np.load(f'D:/ApexOptions/research/books25dec/px/{day}.npz',allow_pickle=False) as z: K=[str(k) for k in z['keys']]; A=z['a']; G=z['age']; base=int(z['base'])
    ix={k:i for i,k in enumerate(K)}; SP=A[ix['NIFTY|SPOT'],:,0].astype(float); L=[]
    def mid(i,s):
        b,a=float(A[i,s,1]),float(A[i,s,3]); return (a+b)/2 if b>0 and a>=b and a<=1.06*b else None
    for t in D[day]:
        _,_,ex,k,rr=t.r['key'].split('|'); cp=1 if rr=='CE' else -1; Ks=float(k); s0=max(t.i0-1,0); s1=max(t.i1-1,s0)      # the last whole second before each deal
        end=dt.datetime.fromisoformat(ex+'T15:30:00+05:30').timestamp(); T0,T1=(end-t.ti)/31536000,(end-t.to)/31536000
        fw=[]
        for c in {x.split('|')[3] for x in K if x.split('|')[1]=='OPT' and x.split('|')[2]==ex}:
            i,j=ix.get(f'NIFTY|OPT|{ex}|{c}|CE'),ix.get(f'NIFTY|OPT|{ex}|{c}|PE')
            if i is None or j is None or float(c)==Ks: continue
            if max(G[i,s0],G[j,s0],G[i,s1],G[j,s1])>2: continue
            m=[mid(i,s0),mid(j,s0),mid(i,s1),mid(j,s1)]
            if None in m: continue
            fw.append((abs(float(c)-SP[s0]),float(c)+(m[0]-m[1])*math.exp(RT*T0),float(c)+(m[2]-m[3])*math.exp(RT*T1)))
        i=ix[t.r['key']]; m0,m1=mid(i,s0),mid(i,s1); d=dict(n=t.n,day=day,net=t.net,scr=t.scr,cp=cp,pairs=len(fw),exp=ex==day)
        if m0 and m1 and SP[s0]>0 and SP[s1]>0:
            dS=SP[s1]-SP[s0]; d['dS']=cp*dS; d['mid']=(m1-m0)*t.q; d['cost']=t.net-(m1-m0)*t.q
            g=SP[s0]*math.exp(RT*T0); v0=iv(m0,g,Ks,T0,cp); v1=iv(m1,SP[s1]*math.exp(RT*T1),Ks,T1,cp)
            if v0:                                                      # spot route, Nifty first, then time, rest
                g1=SP[s1]*math.exp(RT*T0); a=bl(g1,Ks,T0,v0,cp); b=bl(SP[s1]*math.exp(RT*T1),Ks,T1,v0,cp); d['A']=[(a-m0)*t.q,(b-a)*t.q,(m1-b)*t.q]
                if v1: x=bl(g1*math.exp(-RT*(T0-T1)) if False else SP[s0]*math.exp(RT*T1),Ks,T1,v1,cp); d['B']=[(m1-x)*t.q]            # Nifty last: what the move alone was worth at the final volatility and time
            if fw:
                fw.sort(); f0=np.median([x[1] for x in fw[:2]]); f1=np.median([x[2] for x in fw[:2]]); d['dF']=cp*(f1-f0); d['basis']=cp*((f1-f0)-dS); v=iv(m0,f0,Ks,T0,cp); w=iv(m1,f1,Ks,T1,cp)
                if v and w:
                    a=bl(f0+dS,Ks,T0,v,cp); b=bl(f1,Ks,T0,v,cp); c=bl(f1,Ks,T1,v,cp); d['C']=[(a-m0)*t.q,(b-a)*t.q,(c-b)*t.q,(m1-c)*t.q]; d['iv']=[v,w]
        L.append(d)
    out[day]=L; del A
json.dump(out,open(F,'w')); X=[x for v in out.values() for x in v]; print(len(X),'of 334',round(time.time()-t0,1),'s')
if len(X)==334:
    U=[x for x in X if x['scr']]
    for nm,Y in (('usable losers',[x for x in U if x['net']<=0]),('usable winners',[x for x in U if x['net']>0])):
        Z=[x for x in Y if 'A' in x]; l=lambda s:round(s/1e5,2)
        print(nm,len(Y),'split',len(Z),'result',l(sum(x['net'] for x in Z)),'| Nifty first: Nifty, time, rest',[l(sum(x['A'][i] for x in Z)) for i in range(3)],'costs',l(sum(x['cost'] for x in Z)))
        Q=[x for x in Z if 'B' in x]; print('   Nifty last:',len(Q),l(sum(x['B'][0] for x in Q)),'against Nifty first on the same',l(sum(x['A'][0] for x in Q)))
        P=[x for x in Z if 'C' in x]; print('   with a forward from call and put:',len(P),'result',l(sum(x['net'] for x in P)),'Nifty',l(sum(x['C'][0] for x in P)),'forward away from the Nifty print',l(sum(x['C'][1] for x in P)),'time',l(sum(x['C'][2] for x in P)),'volatility',l(sum(x['C'][3] for x in P)),'costs',l(sum(x['cost'] for x in P)),'| same trades by the spot route, rest',l(sum(x['A'][2] for x in P)))
        for cp in (1,-1):
            q=[x for x in P if x['cp']==cp]; print('      ','calls' if cp>0 else 'puts',len(q),'Nifty',l(sum(x['C'][0] for x in q)),'forward',l(sum(x['C'][1] for x in q)),'time',l(sum(x['C'][2] for x in q)),'volatility',l(sum(x['C'][3] for x in q)))
        a,b,n=days([(x['day'],x['C'][3]) for x in P]); a2,b2,n=days([(x['day'],x['C'][1]) for x in P]); print('   ranges: volatility',(a/1e5).round(2),'forward',(a2/1e5).round(2),n,'days')
