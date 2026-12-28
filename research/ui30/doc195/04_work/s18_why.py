"""Step 18: how the losers lost, in four parts that add up. Fixed before looking; one setting, no search. Looks back at closed trades (hindsight).
Option middle price and Nifty's price at the archive second nearest to the purchase and to the sale. The middle price's change is split with the ordinary option
formula, volatility taken from the purchase itself: (1) Nifty's move, (2) time passing, (3) the rest = the option's own volatility getting dearer or cheaper.
(4) the gap between the prices booked and the middle price at both ends, and the charges. 1+2+3+4 = the result after charges."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,math,time,datetime as dt,statistics as st,numpy as np
R='D:/ApexOptions/'; H=R+'research/ui30/doc195/04_work/'; t0=time.time(); F=H+'why.json'; RATE=.065
P=json.load(open(H+'paths.json')); J=json.load(open(H+'acct.json')); out=json.load(open(F)) if os.path.exists(F) else {}
N=lambda x:.5*math.erfc(-x/math.sqrt(2))
def bs(S,K,T,v,cp):
    f=S*math.exp(RATE*T); d=math.exp(-RATE*T)
    if T<=0 or v<=0: return max(cp*(f-K),0)*d
    s=v*math.sqrt(T); a=math.log(f/K)/s+s/2
    return d*cp*(f*N(cp*a)-K*N(cp*(a-s)))
def iv(p,S,K,T,cp):
    lo,hi=.005,3.
    if not(bs(S,K,T,lo,cp)<p<bs(S,K,T,hi,cp)): return None
    for _ in range(60):
        m=(lo+hi)/2
        if bs(S,K,T,m,cp)<p: lo=m
        else: hi=m
    return (lo+hi)/2
for day in sorted({r['day'] for r in P}):
    if day in out: continue
    if time.time()-t0>45: print('stopped before',day,'run again'); break
    z=np.load(R+f'research/books25dec/px/{day}.npz',allow_pickle=False); ix={str(x):i for i,x in enumerate(z['keys'])}; base=int(z['base']); A=z['a']; L=[]
    spot=A[ix['NIFTY|SPOT'],:,0].astype(float)
    for r in (r for r in P if r['day']==day):
        ti=float(J[day]['trades'][r['n']-1]['t_in']); te=ti+r['hold']; a=A[ix[r['key']]].astype(float); i,j=math.floor(ti-.5)-base,math.floor(te-.5)-base; j=max(j,i)
        _,_,exp,K,rr=r['key'].split('|'); K=float(K); cp=1 if rr=='CE' else -1
        end=dt.datetime.fromisoformat(exp+'T15:30:00+05:30').timestamp(); T0,T1=((end-t)/(365*86400) for t in (ti,te))
        m0,m1=(a[i,1]+a[i,3])/2,(a[j,1]+a[j,3])/2; S0,S1=spot[i],spot[j]; d=dict(n=r['n'],ok=r['ok'],out=r['out'],hi=r['hi'],best=r['best_net'],src=r['src'],hold=r['hold'],split=False)
        if all(x>0 and math.isfinite(x) for x in (m0,m1,S0,S1)):
            q=r['qty']; path=cp*(spot[i:j+1]-S0); path=path[np.isfinite(path)&(spot[i:j+1]>0)]; d.update(move=round(cp*(S1-S0),2),fav=round(float(path.max()),2),adv=round(float(path.min()),2))
            v=iv(m0,S0,K,T0,cp)
            if v:
                x=bs(S1,K,T0,v,cp); y=bs(S1,K,T1,v,cp); tot=dict(nifty=(x-m0)*q,time=(y-x)*q,vol=(m1-y)*q); d.update(split=True,iv=round(100*v,2),**{k:round(w,2) for k,w in tot.items()},costs=round(r['out']-(m1-m0)*q,2))
        L.append(d)
    out[day]=L; del A,z
json.dump(out,open(F,'w')); X=[dict(x,day=d) for d,v in out.items() for x in v]; print(len(X),'of',len(P),'trades',round(time.time()-t0,1),'s')
if len(X)==len(P):
    U=[x for x in X if x['ok']]; print('usable',len(U),'| could not be split',sum(not x['split'] for x in U),'| all 334: could not be split',sum(not x['split'] for x in X))
    G=(('losers never green',lambda x:x['out']<=0 and x['best']<=0),('losers small',lambda x:x['out']<=0 and x['best']>0 and x['hi']<5),('losers +5 %',lambda x:x['out']<=0 and x['hi']>=5),('all losers',lambda x:x['out']<=0),('winners',lambda x:x['out']>0))
    for S,nm in ((U,'USABLE'),(X,'ALL 334')):
        print(nm)
        for g,f in G:
            Y=[x for x in S if f(x)]; Z=[x for x in Y if x['split']]; T=sum(x['out'] for x in Z); part={k:sum(x[k] for x in Z) for k in('nifty','time','vol','costs')}
            print(f"  {g:19s} {len(Y):3d} | result {T:+11,.0f} = Nifty {part['nifty']:+11,.0f}, time {part['time']:+9,.0f}, volatility {part['vol']:+10,.0f}, spread+charges {part['costs']:+10,.0f} | Nifty against at the sale {sum(x['move']<0 for x in Z)} of {len(Z)}, typical {st.median(x['move'] for x in Z):+.1f} points; best it did for the trade, typical {st.median(x['fav'] for x in Z):.1f}; under 5 points {sum(x['fav']<5 for x in Z)} | volatility the largest loss {sum(x['vol']<0 and x['vol']<=min(x['nifty'],x['time'],x['costs']) for x in Z)}")
