from lib import *
import pickle,json,glob
E=pd.read_pickle(W+'e.pkl'); rng=np.random.default_rng(5); X=E[E.exp&E.main]; out=[]; P=[]; Q=[]
for r in E[E.exp].itertuples():
    D=B.day(r.day); k=D.ix[B.key(r)]; i=r.i; a=D.ask[k]; b=D.bid[k]; L=D.ltp[k]; sg=1 if r.rr=='CE' else -1; sp=sg*D.spot
    P.append([r.main]+[(a[i+n]/a[i]-1)*100 for n in(10,30,60,120,300,600)]+[(np.nanmin(a[i+1:i+121])/a[i]-1)*100,(np.nanmax(a[i+1:i+121])/a[i]-1)*100])
    # first second in the last 5 minutes at which Nifty stood beyond the 600 s before it; and the low of the move
    f=[t for t in range(i-300,i+1) if sp[t]>np.nanmax(sp[max(0,t-600):t])]
    lo=i-300+int(np.nanargmin(sp[i-300:i+1])); f=[t for t in f if t>=lo]; t0=f[0] if f else i
    out.append(dict(main=r.main,wait=i-t0,prem_since_break=(L[i]/L[t0]-1)*100,prem_low_to_break=(L[t0]/L[lo]-1)*100,pts_since=sp[i]-sp[t0],pts_low=sp[t0]-sp[lo],pts10=sp[i]-sp[i-10],prem10=(L[i]/L[i-10]-1)*100,share=(sp[t0]-sp[lo])/max(1,sp[i]-sp[lo]),ask=a[i]))
o=pd.DataFrame(out); P=np.array(P,float); print('ask after the buy, mean % at 10/30/60/120/300/600 s | lowest, highest ask within 120 s (median)')
for n,m in(('MAIN',P[:,0]==1),('WIDE',P[:,0]>=0)): print(n,m.sum(),np.nanmean(P[m,1:7],0).round(2),'median',np.nanmedian(P[m,1:7],0).round(2),np.nanmedian(P[m,7:],0).round(1))
print('MAIN medians\n',o[o.main].median(numeric_only=True).round(2).to_string(),'\nmeans\n',o[o.main].mean(numeric_only=True).round(2).to_string())
V,R,Z,zr,E2=pickle.load(open(W+'r.pkl','rb'))
sl=[];dl=[];tl=[]
for p in glob.glob('D:/ApexOptions/data/paper/2026-1[12]-??.json'):
    j=json.load(open(p,encoding='utf-8')); 
    for t in (j.get('c20_9y') or {}).get('trades') or []:
        if t.get('trigger_ltp') and t.get('dte_in')==0: sl.append(100*(t['entry']/t['trigger_ltp']-1)); dl.append(t.get('fill_delay_s')); tl.append(100*(t['entry_ask']/t['entry']-1) if t.get('entry_ask') else np.nan)
print('signal to fill, expiry, c20_9y: n',len(sl),'slip %% mean %.2f median %.2f, delay s mean %.2f max %.1f, ask over booked price %.2f'%(np.mean(sl),np.median(sl),np.mean(dl),np.max(dl),np.nanmean(tl)))
# R4 and R5 on two years
VV,OUT,RN=pickle.load(open(W+'two.pkl','rb')); t=OUT[20]; g=np.array([x[0] for x in t]); run=np.array([x[3] for x in t]); b=np.array([x[4][0] for x in t]); mi=np.array([x[1] for x in t]); px=np.array([x[5] for x in t]); u=np.unique(g); odd=np.isin(g,u[::2]); h=g<u[len(u)//2]
def bt(x,g):
    U,i=np.unique(g,return_inverse=True); S=np.bincount(i,x); C=np.bincount(i); j=rng.integers(0,len(U),(4000,len(U))); return np.percentile(S[j].sum(1)/C[j].sum(1),[2.5,97.5]).round(2)
zz=np.array([r[2][0] for r in RN]); zu=np.array([r[1] for r in RN])
for Xx in(15,20,25,30,40):
    z=run>=Xx; print('R4 two-year refuse >=%d: refused %d win %d lose %d mean %+.2f'%(Xx,z.sum(),(b[z]>0).sum(),(b[z]<=0).sum(),b[z].mean()),bt(b[z],g[z]),'kept %+.2f'%b[~z].mean(),bt(b[~z],g[~z]),'refused by odd/even/first/second %+.2f %+.2f %+.2f %+.2f'%(b[z&odd].mean(),b[z&~odd].mean(),b[z&h].mean(),b[z&~h].mean()),'kept same %+.2f %+.2f %+.2f %+.2f'%(b[~z&odd].mean(),b[~z&~odd].mean(),b[~z&h].mean(),b[~z&~h].mean()),'random refused %+.2f kept %+.2f'%(zz[zu>=Xx].mean(),zz[zu<Xx].mean()))
print('two-year, run>=30 by hour and premium'); d=pd.DataFrame(dict(b=b,big=run>=30,hr=9+(mi+15)//60,cheap=pd.cut(px,[0,40,80,120,999]),g=g)); print(d.pivot_table(index='hr',columns='big',values='b',aggfunc=['size','mean']).round(2).to_string()); print(d.pivot_table(index='cheap',columns='big',values='b',aggfunc=['size','mean']).round(2).to_string())
print('top ten sum %.0f of total %.0f'%(np.sort(b)[-10:].sum(),b.sum()))
t2=OUT[10]; g2=np.array([x[0] for x in t2]); b2=np.array([x[4][0] for x in t2]); r2=np.array([x[3] for x in t2]); q=[]
for _ in range(4000):
    s=rng.choice(u,len(u)); q.append(0)
    if _==0: idx1={d:b[g==d] for d in u}; idx2={d:b2[g2==d] for d in u}
    q[-1]=np.concatenate([idx2[d] for d in s]).mean()-np.concatenate([idx1[d] for d in s]).mean()
print('R5: 10 points %+.2f n %d run %.1f vs 20 points %+.2f n %d; difference'%(b2.mean(),len(b2),r2.mean(),b.mean(),len(b)),np.percentile(q,[2.5,97.5]).round(2),'odd %+.2f vs %+.2f even %+.2f vs %+.2f'%(b2[np.isin(g2,u[::2])].mean(),b[odd].mean(),b2[~np.isin(g2,u[::2])].mean(),b[~odd].mean()),'first/second half %+.2f %+.2f vs %+.2f %+.2f'%(b2[g2<u[len(u)//2]].mean(),b2[g2>=u[len(u)//2]].mean(),b[h].mean(),b[~h].mean()))
# sq / adv
T=B.trades(); 
for n in('sq_expand','adv_expand'):
    x=T[T.book==n]; print(n,len(x),x.day.nunique(),'by run2m',[(lo,int(((x.prem120>=lo)&(x.prem120<hi)).sum()),round(x[(x.prem120>=lo)&(x.prem120<hi)].real_net.mean(),2)) for lo,hi in((-99,5),(5,10),(10,15),(15,999))],'expiry n',(x.dte==0).sum())
