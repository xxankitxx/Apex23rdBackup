from lib import *
T=pd.read_pickle('T.pkl'); ALL=E16+L30
bk=lambda b:T[T.book==b].copy()
def later(old,new,tag):
    o=old.assign(c=old.c1); n=new.assign(c=new.c1); print(f'  {tag} one second later: old {one(o[o.day.isin(L30)])} | new {one(n[n.day.isin(L30)])}'); cmp(o,n,L30,'30 later')
print('##### 1. c20_9y, old move, normal days')
y=bk('c20_9y'); x=bk('c20_9x'); s=bk('c20_9s'); nrm=y.dte>0
# (a) my own arm on Nifty seconds
def ages(d,ts):
    sp=B.day(d).spot.astype(float); N=15300*2; f=np.full(B.N,np.nan); p=np.nan
    for i in range(900,B.N):
        v=sp[i]
        if v>0: p=v if not p==p else p+(v-p)/5
        f[i]=p
    s=pd.Series(f); hi=s.rolling(1200).max().shift(1).values; lo=s.rolling(1200).min().shift(1).values
    out={}; arm=None; ts=sorted(ts); hist=[]
    for i in range(900+1202,B.N):
        if not hi[i]==hi[i]: continue
        v=f[i]-f[i-1200]; sd=1 if f[i]>hi[i] and v>=40 else -1 if f[i]<lo[i] and v<=-40 else 0
        if sd:
            if arm is None or arm[0]!=sd: arm=[sd,f[i-1200],f[i],f[i],i]
            else: arm[2]=f[i]; arm[3]=f[i]
            continue
        if arm is None: continue
        if i-arm[4]>900: arm=None; continue
        sd=arm[0]; arm[2]=max(arm[2]*sd,f[i]*sd)*sd; arm[3]=min(arm[3]*sd,f[i]*sd)*sd
        im=abs(arm[2]-arm[1]); rt=abs(arm[2]-arm[3])
        if rt>.75*im: arm=None; continue
        if rt>=.5*im and (f[i]-arm[3])*sd>=5: hist.append((i,sd,i-arm[4])); arm=None
    return hist
age=pd.Series(np.nan,index=y.index)
for d,g in y[nrm].groupby('day'):
    h=ages(d,g.i)
    for r in g.itertuples():
        m=[z for z in h if abs(z[0]-r.i)<=40 and z[1]==(1 if r.rr=='CE' else -1)]
        if m: age[r.Index]=min(m,key=lambda z:abs(z[0]-r.i))[2]
print('  normal trades',nrm.sum(),'arm found',age[nrm].notna().sum())
keep=~(nrm&(age>660)); full(y,y[keep],'(a) replayed arm'); rdrop(y[nrm],keep[nrm]); later(y,y[keep],'a')
# (b) live: c20_9y normal trade that c20_9x also took and c20_9s did not
def has(b,r): z=b[(b.day==r.day)&(b.rr==r.rr)&((b.i-r.i).abs()<=5)]; return len(z)>0
kb=pd.Series(True,index=y.index)
for r in y[nrm].itertuples():
    if r.day in set(s.day) and not has(s,r): kb[r.Index]=False
full(y,y[kb],'(b) c20_9y minus trades live c20_9s did not take (normal days)'); 
print(y[nrm&~kb][['day','i','c']].assign(age=age).to_string()); print(y[~keep][['day','i','c']].assign(age=age).to_string())
for cut in (480,780): k=~(nrm&(age>cut)); print('cut',cut); cmp(y,y[k],L30,'30')
rdrop(y[nrm],kb[nrm])
print('##### 2. forecast sale on normal days')
f=bk('fx_c20_9y'); print('  fx reasons',f.reason.astype(str).str[:28].value_counts().head(8).to_dict())
D0=[d for d in ALL if d in set(f.day)]; f=f.sort_values(['day','i'])
isf=f.reason.astype(str).str.contains('FORECAST|FC|forecast',regex=True)
pj=f.groupby('day').j.shift(); pf=isf.groupby(f.day).shift().fillna(False).astype(bool)
fp=f[~(pf&(f.i-pj<60))]
S=[d for d in L30 if d in set(f.day)]; yy=y[y.day.isin(S)]
new=pd.concat([yy[yy.dte==0],f[(f.dte>0)&f.day.isin(S)]]); newp=pd.concat([yy[yy.dte==0],fp[(fp.dte>0)&fp.day.isin(S)]])
full(yy,new,'fx normal days, as traded'); full(yy,newp,'fx normal days, quick buy-backs dropped'); later(yy,newp,'fx')
print('  normal days only: y',one(yy[yy.dte>0]),'| fx',one(newp[newp.dte>0]))
# paired
rows=[]
for r in yy[yy.dte>0].itertuples():
    z=f[(f.day==r.day)&(f.key==r.key)&((f.i-r.i).abs()<=5)]
    if len(z): rows.append((r.day,r.i,r.j,z.iloc[0].j,r.c,z.iloc[0].c,r.key,z.iloc[0].c1,r.c1))
P=pd.DataFrame(rows,columns='day i jy jf cy cf key cf1 cy1'.split()); ch=P[P.jy!=P.jf]
print('  same entry pairs',len(P),'sold differently',len(ch),'mean change %.2f median %.2f'%((ch.cf-ch.cy).mean(),(ch.cf-ch.cy).median()),'later %.2f'%(ch.cf1-ch.cy1).mean(),'better',(ch.cf>ch.cy).sum(),'without best two changes %.2f'%np.sort((ch.cf-ch.cy).values)[:-2].mean())
rr=np.random.default_rng(1); hf=(ch.jf-ch.i).values; q=[]
for _ in range(400):
    v=[]
    for d,g in []: pass
    q.append(0)
DD={}
for d,g in ch.groupby('day'):
    D=B.day(d)
    for r in g.itertuples(): DD[r.Index]=(D.bid[D.ix[r.key]].copy(),D.ask[D.ix[r.key]][r.i])
def shuf():
    h=rr.permutation(hf); return np.mean([(DD[r.Index][0][min(r.i+h[n],r.jy)]/DD[r.Index][1]-1)*100-.3-r.cy for n,r in enumerate(ch.itertuples())])
q=np.array([shuf() for _ in range(1000)]); m=(ch.cf-ch.cy).mean(); print('  random holds shuffled among the trades (capped at own sale): %.2f, as good %.0f %%'%(q.mean(),100*(q>=m).mean()))
print('##### 3. futures_only with 30-min trend')
def tr(b):
    z=bk(b); k=(z.tr30*z.dir>=20); return z,k
for b in ('futures_only','random_entry','m1.5_s0.4','m2.0_s0.5_novol'):
    z,k=tr(b); 
    if not len(z): continue
    full(z,z[k],f'{b} (trend missing {z.tr30.isna().sum()})'); rdrop(z,k)
z,k=tr('futures_only'); later(z,z[k],'fut'); kk=z[k&z.day.isin(L30)]; print('  kept without 8 Dec',one(kk[kk.day!='2026-12-08'])); print('  expiry',one(kk[kk.dte==0]),'normal',one(kk[kk.dte>0])); print('  kept early+30',one(z[k]))
z2=z[z.tr30.notna()]; print('  only where trend known: keep',one(z2[(z2.tr30*z2.dir>=20)&z2.day.isin(L30)]),'| drop',one(z2[~(z2.tr30*z2.dir>=20)&z2.day.isin(L30)]))
print('##### 6. ch_break rent')
c=bk('ch_break'); rent=c.why2.astype(str).str.extract(r'rent ([\d.]+)')[0].astype(float); print('  rent read',rent.notna().sum(),'of',len(c))
for th in (1.25,1.5,2.0): k=(rent>=th); full(c,c[k],f'rent>={th}'); rdrop(c,k)
later(c,c[rent>=1.5],'ch')
