from lib import *
import pickle,sqlite3
O2=pd.concat([pd.read_pickle(f) for f in sorted(glob.glob(W+'of*.pkl'))]); O2=O2[(O2.day<'2026-10-17')&(O2.who=='fade')]; FA=[]
for f in glob.glob('D:/ApexOptions/research/shadow30/agents/02_work/h_*.pkl'):
    R=pickle.load(open(f,'rb'))[0]
    for ex in ('mid','60min','far'): FA+=[dict(x,ex=ex) for x in R[('I7',ex)]]
FA=pd.DataFrame(FA); print(FA.head(3).to_string()); FA=FA[FA.day<'2026-10-17']; m=FA[FA.ex=='mid'].merge(O2,on='day'); m['dt']=m.t_in/60-m.m; m['ATM']=0
print('buy time theirs minus mine, minutes',m['dt'].describe().round(1).to_dict())
for n,q in (('same side, same minute',m[(m.sg==m.s)&(m['dt'].abs()<=1.01)]),('same side, later/earlier',m[(m.sg==m.s)&(m['dt'].abs()>1.01)]),('other side',m[m.sg!=m.s])): print(n,len(q),'theirs',q.cost.mean().round(2),'mine mid',q['mid'].mean().round(2),'real',q.real.mean().round(2),'link',q[['cost','mid']].corr().iloc[0,1].round(2),'| theirs without best 5',q.cost.sort_values()[:-5].mean().round(2))
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True); EXP=dict(con.execute("select day,expiry from expiries"))
# reprice THEIR signals (their minute, side, strike) with the live exits, buying at the open of the next minute
src=open(W+'y1.py').read(); ns={}; exec(src[src.index('def runx'):src.index("days=sorted(T)")],{'np':np},ns); runx=ns['runx']; R=[]
for x in FA[FA.ex=='mid'].itertuples():
    e=EXP[x.day]; sb=np.full((375,4),np.nan); o=sb.copy(); mi=lambda ts:int(ts[11:13])*60+int(ts[14:16])-555
    for ts,*v in con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(x.day+" 09:15",x.day+" 15:30")):
        if 0<=mi(ts)<375: sb[mi(ts)]=v
    sc=pd.Series(sb[:,3]).ffill().bfill().to_numpy(); K=float(round(sc[x.t_in//60-1]/50)*50-x.sg*50)
    for ts,*v in con.execute("select ts,o,h,l,c from bars where kind='opt' and expiry=? and strike=? and right=? and interval='1minute' and ts between ? and ?",(e,K,'call' if x.sg>0 else 'put',x.day+" 09:15",x.day+" 15:30")):
        if 0<=mi(ts)<375: o[mi(ts)]=v
    if np.isfinite(o[:,3]).sum()<200: continue
    sb=pd.DataFrame(sb).ffill().bfill().to_numpy(); o=pd.DataFrame(o).ffill().bfill().to_numpy(); q=int(np.ceil(x.t_in/60)); mid=(sb[:15,1].max()+sb[:15,2].min())/2
    en=o[q,0]; r3=o[345,0]/en-1
    for t in range(q,345):
        if o[t,2]<=en*.9: r3=(.9 if t==q else min(.9,o[t,0]/en))-1; break
        if (sb[t,3]-mid)*x.sg>=0: r3=o[t+1,0]/en-1; break
    R.append((x.day,x.cost,100*r3-.51,100*runx(o,sb,q,x.sg,'n')[0]-.51,100*runx(o,sb,q,x.sg,'br')[0]-.51,getattr(x,'entry',np.nan),en,x.t_in%60))
R=pd.DataFrame(R,columns='day theirs mid live br e0 en sec'.split()); print('THEIR signals',len(R),R[['theirs','mid','live','br']].mean().round(2).to_dict(),'halves live',R.live[R.day<'2025-11-01'].mean().round(2),R.live[R.day>='2025-11-01'].mean().round(2),'lost',(R.live<=0).sum(),'link',R[['theirs','mid']].corr().iloc[0,1].round(2)); print(R.sec.value_counts().head(3).to_dict(),R[['e0','en']].mean().round(2).to_dict()); d=R.theirs-R.mid; print('theirs - mine on their signals: mean',d.mean().round(2),'top 5 days',R.assign(d=d).sort_values('d').tail(5).round(1).to_string())
