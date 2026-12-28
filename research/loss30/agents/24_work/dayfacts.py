"""day facts for all sessions, both sets -> days.pkl; and the running trend state per minute"""
import sqlite3,pickle,sys,numpy as np,pandas as pd; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True); S={}
for ts,*v in con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts>='2024-09-15'"):
    m=int(ts[11:13])*60+int(ts[14:16])-555
    if 0<=m<375: S.setdefault(ts[:10],np.full((375,4),np.nan))[m]=v
F=L.facts(); EXP={d:e for d,e in con.execute("select day,expiry from expiries") if str(e)[:2]=='20'}; ST={d:v[0] for d,v in pickle.load(open('strad.pkl','rb')).items()}
for d in L.ALL:
    D=L.B.day(d); sp=pd.Series(D.spot[900:900+22500]).where(lambda x:x>0).ffill().bfill().values.reshape(375,60); S[d]=np.stack([sp[:,0],sp.max(1),sp.min(1),sp[:,-1]],1)
    e=min(k.split('|')[2] for k in D.keys if '|OPT|' in k and k.split('|')[2]>=d); EXP[d]=e; k=int(round(S[d][5,3]/50)*50); i=900+359
    q=[D.ltp[D.ix[x],i] if (x:=f'NIFTY|OPT|{e}|{k}|{r}') in D.ix else np.nan for r in ('CE','PE')]
    if not np.isfinite(sum(q)):
        # nearest strike with both
        ks=sorted({int(x.split('|')[3]) for x in D.keys if f'|OPT|{e}|' in x},key=lambda y:abs(y-S[d][5,3]))
        for kk in ks[:4]:
            a,b=(f'NIFTY|OPT|{e}|{kk}|{r}' for r in ('CE','PE'))
            if a in D.ix and b in D.ix and D.ltp[D.ix[a],i]>0 and D.ltp[D.ix[b],i]>0: q=[D.ltp[D.ix[a],i],D.ltp[D.ix[b],i]]; q=[sum(q)-abs(kk-S[d][5,3]),0]; break
    ST[d]=sum(q)
ds=sorted(d for d in S if np.isfinite(S[d][:,3]).sum()>300); rows=[]; TR={}
all_e=sorted(set(EXP.values())); 
for i,d in enumerate(ds):
    a=pd.DataFrame(S[d]).ffill().bfill().values; o=a[0,0]; H=np.maximum.accumulate(a[:,1]); Lo=np.minimum.accumulate(a[:,2]); R=H-Lo; TR[d]=(np.abs(a[:,3]-o)/np.maximum(R,1),R/o*100,np.sign(a[:,3]-o))
    p=pd.DataFrame(S[ds[i-1]]).ffill().bfill().values if i else None; e=EXP.get(d); left=ds[i:]; tte=sum(1 for x in ds if d<=x<e) if e else np.nan
    if e and e>ds[-1]: tte=int(np.busday_count(d,e))
    T=((pd.Timestamp(e)-pd.Timestamp(d)).days+(375-6)/375*.27)/365 if e else np.nan
    rows.append(dict(day=d,E=int(e==d) if e else np.nan,T=min(tte,3) if e else np.nan,Y=(p[:,1].max()-p[:,2].min())/p[-1,3]*100 if i else np.nan,G=abs(o/p[-1,3]-1)*100 if i else np.nan,R15=R[14]/o*100,R45=R[44]/o*100,V=ST.get(d,np.nan)/o/np.sqrt(T)*100 if e else np.nan,W45=TR[d][0][44],range=R[-1]/o*100,close_eff=TR[d][0][-1]))
X=pd.DataFrame(rows).set_index('day')
for c in ('Y','G','R15','R45','V'): X[c+'k']=(X[c]>X[c].shift(1).rolling(20,min_periods=10).median()).astype(float).where(X[c].notna()&X[c].shift(1).rolling(20,min_periods=10).median().notna())
X['Ek']=X.E; X['Tk']=X['T'].clip(upper=2); X['W45k']=(X.W45>=.5).astype(float)
RM=pd.DataFrame({d:TR[d][1] for d in ds}).T.shift(1).rolling(20,min_periods=10).median()      # usual range by each minute
pickle.dump((X,TR,RM),open('days.pkl','wb')); h=X[X.index<'2026-10-17'].dropna(subset=['E']); print(len(h),h.filter(like='k').mean().round(2).to_dict()); l=X.loc[L.ALL]; print(len(l),l.filter(like='k').mean().round(2).to_dict()); print(l.round(2).to_string())
