# Part A: the document's account counts, from its words. Losing trades first.
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import glob,time
import numpy as np, pandas as pd
W='D:/ApexOptions/research/ui30/doc195/05_work/'; T=time.time()
if not os.path.exists(W+'paths.pkl.gz'):
    x=pd.concat([pd.read_pickle(W+f'f_{p}.pkl.gz') for p in range(16)],ignore_index=True); x.to_pickle(W+'paths.pkl.gz')
x=pd.read_pickle(W+'paths.pkl.gz'); print('different trades of all books',len(x),'days',x.session.nunique())
d=pd.read_pickle(W+'ledger.pkl.gz'); d=d[d.acct].copy(); d['end']=d.t_out.where(d.t_out.notna(),d.t_in+d.hold_s); d['gapown']=d.gap.astype(str).eq('True')
a=x[x.acct].merge(d[['session','key','t_in','end','paid_per_unit','gapown','book']].rename(columns={'paid_per_unit':'paid'}),on=['session','key','t_in','end','paid'],how='left')
print('account trades',len(a),'gap flag differs from a twin',int((a.gap!=a.gapown).sum()))
def screen(z,gap='gapown',near='near'): return (~z[gap].astype(bool))&(z[near].abs()<=1)&(z.share>=.8)&(z.hole<=10)&(z['first']<=5)
a['ok']=screen(a); g=a[a.ok]; L=g[g.net<0]; Wn=g[g.net>0]
print('pass the screen',len(g),'lost',len(L),'won',len(Wn))
def count(z,h=60,paid='paid',net='net'):
    s=z[z[f'lows{h}'].notna()]; off=s[paid]-s[f'lows{h}']; need=(-s[net]/s.qty).clip(lower=0); ch=off>.001
    return dict(n=len(z),sized=len(s),cheaper=int(ch.sum()),never=int((~ch).sum()),med_off=round(off.median(),3),med_need=round(need.median(),3),enough=int((off>=need).sum()) if len(s) else 0)
cl=count(L); cw=count(Wn); print('LOST',cl); print('median need over all 174',round((-L.net/L.qty).median(),3)); print('WON',cw)
s=L[L.lows60.notna()&L.t_cheap.notna()]; print('lost, later cheaper, had a bid 5 % up before that',int((s.peak_before>=5).sum()))
for nm,z in (('LOST',L),('WON',Wn)):
    q=z[(z.end-z.t_in>=60)&(z.ns60>=10)]; print('held a minute, ten sized asks',nm,count(q))
for h in (30,60,120): print(h,'s  lost',count(L,h),' won',count(Wn,h))
b=a; print('no screen: LOST',count(b[b.net<0]),'WON',count(b[b.net>0]))
a.to_pickle(W+'acct.pkl.gz'); print(round(time.time()-T,1),'s')
