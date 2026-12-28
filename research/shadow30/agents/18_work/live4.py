# forward from option pairs (K + call mid - put mid, nearest strike with both quotes); lead 1 arm age and lead 6 false break again
from lib import *
exec(open('live3.py').read().split("print('##### 6b")[0].split("print('##### 9")[0])
def fwd(d):
    D=B.day(d); P={}
    for k in D.keys:
        if '|OPT|' in k: _,_,e,K,r=k.split('|'); P.setdefault((e,float(K)),{})[r]=D.ix[k]
    e0=min(e for e,_ in P); S=pd.Series(D.spot).ffill().values; out=np.full(B.N,np.nan); bd=np.full(B.N,1e9)
    for (e,K),v in P.items():
        if len(v)<2 or e!=e0: continue
        m=lambda q:np.where((D.bid[q]>0)&(D.ask[q]>0),(D.bid[q]+D.ask[q])/2,np.nan); f=K+m(v['CE'])-m(v['PE']); g=np.abs(K-S); u=(g<bd)&np.isfinite(f); out[u]=f[u]; bd[u]=g[u]
    b=np.nanmedian(out-S); return np.where(np.isfinite(out),out,S+b),np.isfinite(out[900:23000]).mean()
def smooth(f):
    s=np.full(B.N,np.nan); p=np.nan
    for i in range(900,B.N):
        v=f[i]
        if v==v and v>0: p=v if p!=p else p+(v-p)/5
        s[i]=p
    return s
y=bk('c20_9y'); s9=bk('c20_9s'); r=bk('rev_fbreak'); age=pd.Series(np.nan,index=y.index); rows=[]; hit=tot=0; cov=[]
for d in E16+L30:
    g=y[(y.day==d)&(y.dte>0)]; nd=(T[T.day==d].dte>0).all()
    if not nd: continue
    F,c=fwd(d); cov.append(c); f=smooth(F); D=B.day(d)
    s=pd.Series(f); hi=s.rolling(1200).max().shift(1).values; lo=s.rolling(1200).min().shift(1).values; arm=None; h=[]
    for i in range(2102,B.N-3):
        if hi[i]!=hi[i]: continue
        v=f[i]-f[i-1200]; sd=1 if f[i]>hi[i] and v>=40 else -1 if f[i]<lo[i] and v<=-40 else 0
        if sd:
            if arm is None or arm[0]!=sd: arm=[sd,f[i-1200],f[i],f[i],i]
            else: arm[2]=max(arm[2]*sd,f[i]*sd)*sd; arm[3]=arm[2]
            continue
        if arm is None: continue
        if i-arm[4]>900: arm=None; continue
        sd=arm[0]; arm[2]=max(arm[2]*sd,f[i]*sd)*sd; arm[3]=min(arm[3]*sd,f[i]*sd)*sd; im=abs(arm[2]-arm[1]); rt=abs(arm[2]-arm[3])
        if rt<.5*im: continue
        if rt>.75*im: arm=None; continue
        if (f[i]-arm[3])*sd>=5: h.append((i,sd,i-arm[4])); arm=None
    for q in g.itertuples():
        m=[z for z in h if abs(z[0]-q.i)<=40 and z[1]==(1 if q.rr=='CE' else -1)]
        if m: age[q.Index]=min(m,key=lambda z:abs(z[0]-q.i))[2]
    def fb(a):
        out=[]; ep={1:None,-1:None}; hi=lo=f[900:][np.isfinite(f[900:])][0]; hii=loi=900; free=0; n=0
        for i in range(901,B.N-2500):
            x=f[i]
            if x!=x: continue
            for sg in (1,-1):
                e=ep[sg]; lv,li=(hi,hii) if sg>0 else (lo,loi)
                if e is None:
                    if sg*(x-lv)>0 and i-li>=a: ep[sg]=[lv,i,x]
                    continue
                if sg*(x-e[2])>0: e[2]=x
                if i-e[1]>900 or sg*(e[2]-e[0])>30: ep[sg]=None
                elif sg*(x-e[0])<=-3:
                    if sg*(e[2]-e[0])>=3 and 3600<=i<=19800 and i>=free and n<6: out.append((i,-sg)); free=i+300; n+=1
                    ep[sg]=None
            if x>hi: hi,hii=x,i
            if x<lo: lo,loi=x,i
        return out
    a,b=fb(1200),fb(600)
    for x in r[r.day==d].itertuples(): tot+=1; hit+=any(abs(z[0]-x.i)<=15 for z in a)
    for i,sd in [z for z in b if not any(abs(z[0]-w[0])<=5 for w in a)]:
        best=None
        for key in D.keys:
            if '|OPT|' not in key: continue
            _,_,ex,K,rr=key.split('|')
            if (rr=='CE')!=(sd>0) or not D.ask[D.ix[key],i+1]>0: continue
            g_=abs(float(K)-(D.spot[i]-25*sd))
            if g_<=75 and (best is None or (ex,g_)<best[0]): best=((ex,g_),key)
        if best is None: rows.append((d,i,np.nan,sd)); continue
        k=D.ix[best[1]]; e=D.ask[k,i+1]; bb=D.bid[k]; w=bb[i+2:i+2402]; ok=(w>=1.2*e)|((w<=.87*e)&(w>0)); j=i+2+(int(ok.argmax())+1 if ok.any() else 2399); rows.append((d,i,(bb[min(j,B.N-1)]/e-1)*100-.3,sd))
print('forward from pairs, share of seconds',np.mean(cov)); nr=y.dte>0; print('Leader normal trades',nr.sum(),'arm found',age[nr].notna().sum())
k=~(nr&(age>660)); full(y,y[k],'old move, my arm on the forward'); rdrop(y[nr],k[nr]); rdrop(y[nr],k[nr],E16+L30)
print(y[~k].assign(age=age)[['day','i','age','c']].to_string())
for c in (480,780): q=~(nr&(age>c)); print('cut',c,'refused',(~q).sum()); cmp(y,y[q],L30,'30')
a,b=age[nr&y.day.isin(L30)],y.c[nr&y.day.isin(L30)]; print('age bands, avg result',[(lo,hi,int(((a>lo)&(a<=hi)).sum()),round(b[(a>lo)&(a<=hi)].mean(),2)) for lo,hi in ((-1,240),(240,480),(480,660),(660,901))])
print('rev_fbreak live found',hit,'of',tot); X=pd.DataFrame(rows,columns='day i c sd'.split()); print(X.round(1).to_string()); X=X[X.c.notna()]; print('added trades 30:',one(X[X.day.isin(L30)]),'early:',one(X[X.day.isin(E16)]))
old=bk('rev_fbreak'); full(old,pd.concat([old,X]),'rev_fbreak plus the younger levels')
