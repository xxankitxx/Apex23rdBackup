from lib import *
import math
T=pd.read_pickle('T.pkl'); bk=lambda b:T[T.book==b].copy()
N=lambda x:.5*(1+math.erf(x/2**.5))
print('##### 9 room to move on t28_gap buys')
z=bk('t28_gap'); z['req']=np.nan; z['r15']=np.nan
for r in z.itertuples():
    D=B.day(r.day); sp=D.spot; S=sp[r.i]; w=sp[max(900,r.i-900):r.i+1]; w=w[w>0]; a=D.ask[D.ix[r.key],r.i]
    t=(r.dte*1440+(15.5*60-9*60)-r.i/60)/525600; v=(r.iv or 12)/100; q=v*t**.5; s=1 if r.rr=='CE' else -1
    d1=(math.log(S/r.strike)+v*v*t/2)/q; dl=N(s*d1); ph=math.exp(-d1*d1/2)/(2*math.pi)**.5; gm=ph/S/q; th=S*ph*v/(2*t**.5)/525600
    need=.1*a+15*th; z.loc[r.Index,'req']=(-dl+(dl*dl+2*gm*need)**.5)/gm; z.loc[r.Index,'r15']=w.max()-w.min() if len(w)>60 and r.i>900+840 else np.nan
for k_ in (1.,.75,1.25):
    k=~(z.req>k_*z.r15.clip(lower=1)); full(z,z[k],f'k={k_}'); rdrop(z,k); 
k=~(z.req>z.r15.clip(lower=1)); rdrop(z,k,E16)
rq=bk('t28_req'); full(z,rq,'live t28_req against live t28_gap')
print('##### 6b rev_fbreak with a 10-minute level, on Nifty seconds')
def fb(d,age):
    D=B.day(d); sp=D.spot; f=np.nan; out=[]; ep={1:None,-1:None}; hi=lo=None; free=0; n=0
    for i in range(900,B.N-10):
        v=sp[i]
        if not v>0: continue
        f=v if not f==f else f+(v-f)/5
        if hi is None: hi=lo=f; hii=loi=i; continue
        for sg in (1,-1):
            e=ep[sg]; lv,li=(hi,hii) if sg>0 else (lo,loi)
            if e is None:
                if sg*(f-lv)>0 and i-li>=age: ep[sg]=[lv,i,f]
                continue
            if sg*(f-e[2])>0: e[2]=f
            if i-e[1]>900 or sg*(e[2]-e[0])>30: ep[sg]=None
            elif sg*(f-e[0])<=-3:
                if sg*(e[2]-e[0])>=3 and 3600<=i<=19800 and i>=free and n<6:
                    out.append((i,-sg)); free=i+300; n+=1
                ep[sg]=None
        if f>hi: hi,hii=f,i
        if f<lo: lo,loi=f,i
    return out
r=bk('rev_fbreak'); rows=[]; hit=0; tot=0; ND=[d for d in E16+L30 if (T[T.day==d].dte>0).all()]
for d in ND:
    D=B.day(d); s20=fb(d,1200); s10=fb(d,600)
    for x in r[r.day==d].itertuples(): tot+=1; hit+=any(abs(a-x.i)<=30 for a,_ in s20)
    for tag,s in (('20',s20),('10 only',[a for a in s10 if not any(abs(a[0]-b[0])<=5 for b in s20)])):
        for i,sd in s:
            S=D.spot[i]; best=None
            for key in D.keys:
                if '|OPT|' not in key: continue
                _,_,ex,K,rr=key.split('|'); 
                if (rr=='CE')!=(sd>0) or not D.ask[D.ix[key],i+1]>0: continue
                g=abs(float(K)-(S-25*sd))
                if g<=75 and (best is None or (ex,g)<best[0]): best=((ex,g),key)
            if best is None: rows.append((d,i,np.nan,tag,sd)); continue
            k=D.ix[best[1]]; e=D.ask[k,i+1]; b=D.bid[k]; w=b[i+2:i+2402]; ok=(w>=1.2*e)|((w<=.87*e)&(w>0)); j=i+2+(int(ok.argmax())+1 if ok.any() else 2399)
            rows.append((d,i,(b[j]/e-1)*100-.3,tag,sd))
X=pd.DataFrame(rows,columns='day i c tag sd'.split()); print('  live trades found',hit,'of',tot,'; no contract on tape',X.c.isna().sum())
for t in ('20','10 only'):
    q=X[(X.tag==t)&X.c.notna()]; print('  ',t,'30:',one(q[q.day.isin(L30)]),'| early:',one(q[q.day.isin(E16)])); print(q[q.tag=='10 only'].round(1).to_string())
print('##### 8 levels on live buys of spot_dual_rg')
z=bk('spot_dual_rg'); rng=np.random.default_rng(5)
import re
lo=bk('lvl_trail'); res=[]
for r in z.itertuples():
    D=B.day(r.day); m=lo[(lo.day==r.day)&(lo.key==r.key)&((lo.i-r.i).abs()<=5)]
    if not len(m) or not isinstance(m.iloc[0].lv,str) or m.iloc[0].lv=='null': continue
    LV=json.loads(m.iloc[0].lv); d=1 if r.rr=='CE' else -1; k=D.ix[r.key]; e=D.ask[k,r.i]; b=D.bid[k]; sp=pd.Series(D.spot).ffill().values; L=pd.Series(D.ltp[k,r.i:r.j+1]).ffill(); avg=(L.rolling(30,min_periods=1).mean()/L.iloc[0]-1).values*100; pk=np.maximum.accumulate(avg)
    seg=sp[r.i:r.j+1]; best=np.maximum.accumulate(seg*d)*d
    own=((L.values/L.iloc[0]-1)*100<=-10)|((pk>=20)&(avg<=.8*pk)); own=int(own.argmax()) if own.any() else len(seg)-1
    def lvl(lv):
        lv=sorted([x for x in lv if (x-seg[0])*d>5],key=lambda x:x*d); st=np.zeros(len(seg),bool); open_=np.ones(len(seg),bool)
        for x in lv:
            g=(best-x)*d; near=(g>=-5)&(g<=5)&open_; st|=near&((best-seg)*d>=10); open_&=g>5
        return int(st.argmax()) if st.any() else 10**9
    def pay(j): 
        j=min(r.i+min(j,own)+1,r.j if own==len(seg)-1 and j>=own else B.N-1); return (b[j]/e-1)*100-.3
    lvs=[x for x,_ in LV]; real=[x for x,n in LV if not re.fullmatch(r'\d+',str(n))]
    sh=[]
    for _ in range(60): off=[x+int(rng.integers(15,86))*(1 if rng.random()<.5 else -1) for x in real]; sh.append(pay(lvl(off)))
    res.append((r.day,r.i,pay(10**9),pay(lvl(lvs)),pay(lvl(real)),sh))
W=pd.DataFrame(res,columns='day i none all real sh'.split()); print('  buys',len(W))
mk=lambda c:W[['day','i']].assign(c=W[c]); 
cmp(mk('none'),mk('all'),L30,'all levels'); cmp(mk('none'),mk('real'),L30,'real prices'); cmp(mk('none'),mk('real'),E16,'real prices early')
print('  a trade: none %.2f all %.2f real %.2f'%(W.none.mean(),W['all'].mean(),W.real.mean()),'changed',(W.real!=W.none).sum())
for ds,n in ((L30,'30'),(E16,'early')):
    q=W[W.day.isin(ds)]; base=daily(q.assign(c=q.none),ds).mean(); me=daily(q.assign(c=q.real),ds).mean()-base; s=np.array([daily(q.assign(c=[x[t] for x in q.sh]),ds).mean()-base for t in range(60)]); print(f'  {n}: real {me:+.2f}, moved levels {s.mean():+.2f}, real beats {100*(s<me).mean():.0f} % of draws; per trade real {q.real.mean():+.2f} moved {np.mean([np.mean(x) for x in q.sh]):+.2f}')
