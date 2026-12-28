from sim import *; from ana_exits import dayp,lohi
from agree_j import judge
rng=np.random.default_rng(11); mv=pd.read_csv(W+'moves.csv'); rules=[]
hs=lambda t:(int(t[:2])-9)*3600+int(t[3:])*60
for ds,L in(('30',Q.L30),('early',Q.E16)):
    tr=[];ct=[];miss=0
    for d in L:
        D=B.day(d); s=pd.Series(D.spot).where(lambda v:v>0).ffill().values; o=900
        while not D.spot[o]>0: o+=1
        hi=np.maximum.accumulate(s[o:]);lo=np.minimum.accumulate(s[o:])
        for X in(.20,.25,.30):
            last={1:-9999,-1:-9999}
            for i in range(o+120,END-1800):
                b=s[max(o,i-300)]; g=(s[i]/b-1)*100
                for sg in(1,-1):
                    if sg*g>=X and i-last[sg]>=3600 and (s[i]>=hi[i-o] if sg>0 else s[i]<=lo[i-o]):
                        last[sg]=i
                        for typ in('x','c','c','c','c','c'):
                            if typ=='x': ii,ss=i,sg
                            else: ii,ss=int(rng.integers(o+120,END-1800)),int(rng.choice([1,-1]))
                            k=pick(D,ii+1,ss)
                            if k is None: miss+=typ=='x'; continue
                            a=D.ask[k,ii+1]; e=exits(P(D,k),ii+1,a)
                            if e is None: continue
                            w=ss*(s[ii+1:ii+3601]-s[ii]); u=np.argmax(w>=80) if (w>=80).any() else 1e9; v=np.argmax(w<=-40) if (w<=-40).any() else 1e9
                            (tr if typ=='x' else ct).append(dict(day=d,X=X,i=ii,sg=ss,key=D.keys[k],v=net(P(D,k),e['M'],a),j=e['M'],good=u<v,o30=net(P(D,k),e['E1_30'],a)))
    t=pd.DataFrame(tr);c=pd.DataFrame(ct); t.to_pickle(W+f'M{ds}.pkl'); print('=====',ds,'no contract on tape',miss)
    for X in(.20,.25,.30):
        a,b=t[t.X==X],c[c.X==X]; keep=[];free={}
        for r in a.sort_values(['day','i']).itertuples():
            if r.i>free.get(r.day,-1): keep.append(r.Index); free[r.day]=r.j
        w=a.loc[keep]; dd=dayp(w,L); caught=0;rw=[]
        if ds=='30':
            for m in mv.itertuples():
                S=B.day(m.day).spot; i0,i1=hs(m.t),hs(m.to); f=a[(a.day==m.day)&(a.i>=i0-120)&(a.i<i1)&(a.sg==np.sign(m.pts))]; f=[x for x in f.itertuples() if (S[i1]-S[x.i])/m.pts>=.5]; caught+=bool(f); rw+= [round(f[0].v,1)] if f else []
            q=w.groupby('day').size().reindex(L).fillna(0); rules+=[dict(idea='M1',setting=X,book='new:speed',day=x,old_day_pct=0,new_day_pct=round(dd[x],3),changed_trades=int(q[x])) for x in L]
        op=a[a.i<2400]
        print(f"M1 {X:.2f}: signals {len(a)} on {a.day.nunique()} days, false alarms {(~a.good).sum()}, lost {(a.v<=0).sum()}, avg {a.v.mean():+.2f}, without best 2 {(a.v.sum()-a.v.nlargest(2).sum())/max(1,len(a)-2):+.2f}, 30-min hold {a.o30.mean():+.2f} | random n{len(b)} false {(~b.good).mean():.2f} avg {b.v.mean():+.2f} | before 09:40: {len(op)} avg {op.v.mean():+.2f} | big moves caught {caught}/30 their trades {rw} | taken one at a time {len(w)} {judge(dd*0,dd,L)}")
if rules: pd.DataFrame(rules).to_csv(W+'rules_m1.csv',index=False)
