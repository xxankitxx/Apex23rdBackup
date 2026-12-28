import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
W='research/ui30/doc195/02_work/'; H=10; rng=np.random.default_rng(195)
L=pd.read_pickle(W+'all.pkl.gz'); wi=np.load(W+'windows.npz')['win_in']; last=np.round(wi[:,:,0].astype(float),2)
print('files with trades',L.day.nunique(),'rows',len(L),'books with trades',L.book.nunique()); A=pd.read_pickle(W+'acct2.pkl'); print('334: observed',int((A.status=='observed').sum()),'| rows with no stored sale time, by day',L[L.t_out.isna()].day.value_counts().to_dict(),'| account rows of 19 Oct',int((A.day=='2026-10-19').sum()))
tf=(L.true_fill.astype(str)=='True').values; q=L.qty.values.astype(float); p=np.where(tf,L.fill_entry,L.entry).astype(float); s=np.where(tf,L.fill_exit,L.exit).astype(float); cap=np.where(L.day<'2026-11-02',3510,1755)
fee=lambda px,buy: 1.18*(20*np.ceil(q/cap)+.0003563*px*q)+px*q*(.00003 if buy else .0015)
out=np.where(tf,L.net_rs.astype(float),(s-p)*q-fee(p,True)-fee(s,False)); L['out']=out; L['pct']=100*out/(p*q)
e=L.entry.values.astype(float); m1=100*(last[:,H-1]/e-1); m0=100*(last[:,H]/e-1); L['rep']=np.minimum(np.abs(m1),np.abs(m0)); L['old']=L.trade_age_in.astype(float)>3600
L['f_price']=~(L.near.abs()<=1); L['f_other']=(L.gap.astype(str)=='True')|~(L.share>=.8)|~(L.gap_long<=10)|~(L.first_s<=5)
L['bad']=L.f_price|L.f_other; L['bad2']=(~(L.rep<=1))|L.old|L.f_other
L['paid_']=p; L['sold_']=s; L['e2']=L.t_out.fillna(L.hold_s); D=L.drop_duplicates(['day','key','t_in','e2','paid_','sold_','qty','true_fill'])
print('\ndistinct executions',len(D),'| pass the document screen',int((~D.bad).sum()),'losers among them',int((D.out[~D.bad]<0).sum()),'| pass the repaired screen',int((~D.bad2).sum()))
for nm,b in (('document',D.bad),('repaired',D.bad2)):
    w,l=D.out>0,D.out<0; print(f' {nm}: removes {int((b&w).sum())} of {int(w.sum())} winners = {100*(b&w).sum()/w.sum():.1f} %, {int((b&l).sum())} of {int(l.sum())} losers = {100*(b&l).sum()/l.sum():.1f} %; mean result kept {D.pct[~b].mean():+.2f} %, removed {D.pct[b].mean():+.2f} %')
g=D.groupby('day').apply(lambda z: pd.Series(dict(bw=(z.bad&(z.out>0)).sum(),w=(z.out>0).sum(),bl=(z.bad&(z.out<0)).sum(),l=(z.out<0).sum(),ps=z.pct[~z.bad].sum(),pn=(~z.bad).sum(),qs=z.pct[z.bad].sum(),qn=z.bad.sum()))).values
o=[]; 
for _ in range(5000):
    t=g[rng.integers(0,len(g),len(g))].sum(0); o.append((100*t[0]/t[1]-100*t[2]/t[3],t[6]/max(1,t[7])-t[4]/t[5]))
o=np.array(o); print(' document screen, removed share of winners minus losers, 95 % by days',np.round(np.quantile(o[:,0],[.025,.975]),1),'points; mean result removed minus kept 95 %',np.round(np.quantile(o[:,1],[.025,.975]),2))
F=D[D.f_price&~D.f_other]; up=F[F.near>0]; dn=F[F.near<0]; print(' thrown out for price only',len(F),': price rose in that second',len(up),'won',round(100*(up.out>0).mean(),1),'% mean',round(up.pct.mean(),2),'| fell',len(dn),'won',round(100*(dn.out>0).mean(),1),'% mean',round(dn.pct.mean(),2),'| kept won',round(100*(D.out[~D.bad]>0).mean(),1),'%')
import sys; sys.path.insert(0,W); import points as P
R5=P.build(5); R0=pd.read_pickle(W+'R.pkl'); pd.set_option('display.width',250)
print('\nfive points when a quote carried up to 5 s is allowed'); print(pd.concat([P.five(R0,'all, age 0'),P.five(R5,'all, up to 5 s'),P.five(R0[~R0.bad],'282, age 0'),P.five(R5[~R5.bad],'282, up to 5 s'),P.five(R0[A.trade_age_in.astype(float).values<3600],'333, no frozen')],axis=1).to_string())
