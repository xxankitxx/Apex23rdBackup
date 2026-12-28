import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
W='research/ui30/doc195/02_work/'; A=pd.read_pickle(W+'acct2.pkl'); R=pd.read_pickle(W+'R.pkl'); A['out']=R.out
A['oth']=A.gapb|A.f_gap|A.f_share|A.f_late; A['mins']=A.hold_s/60
def tab(D,nm):
    b=pd.cut(D.mins,[-1,1,5,15,30,1000],labels=['under 1','1-5','5-15','15-30','over 30']); print('\n'+nm); print(D.groupby(b).apply(lambda z: pd.Series(dict(trades=len(z),won_pct=round(100*(z.out>0).mean(),1),gap_flag_pct=round(100*z.oth.mean(),1),price_flag_pct=round(100*z.f_price.mean(),1)))).to_string())
tab(A,'334 account trades by minutes held'); print('gap or ledger flag: held median',round(A.mins[A.oth].median(),1),'min; not flagged',round(A.mins[~A.oth].median(),1))
L=pd.read_pickle(W+'all.pkl.gz'); tf=(L.true_fill.astype(str)=='True').values; q=L.qty.values.astype(float); p=np.where(tf,L.fill_entry,L.entry).astype(float); s=np.where(tf,L.fill_exit,L.exit).astype(float); cap=np.where(L.day<'2026-11-02',3510,1755)
fee=lambda px,buy: 1.18*(20*np.ceil(q/cap)+.0003563*px*q)+px*q*(.00003 if buy else .0015)
L['out']=np.where(tf,L.net_rs.astype(float),(s-p)*q-fee(p,True)-fee(s,False)); L['mins']=L.hold_s/60; L['gapb']=L.gap.astype(str)=='True'; L['f_price']=~(L.near.abs()<=1); L['f_gap']=~(L.gap_long<=10); L['f_share']=~(L.share>=.8); L['f_late']=~(L.first_s<=5); L['oth']=L.gapb|L.f_gap|L.f_share|L.f_late
D=L.drop_duplicates(['day','key','t_in','t_out','hold_s','entry','exit','qty']); tab(D,'every distinct trade by minutes held')
print('\nflags in every distinct trade: ledger gap',int(D.gapb.sum()),'long gap',int(D.f_gap.sum()),'thin',int(D.f_share.sum()),'late',int(D.f_late.sum()))
for b in ('apex_edge','spot_orb45','random_entry','conductor'):
    z=L[L.book==b]; o=z[z.oth]; print(f'{b:12} rows {len(z)} median held {z.mins.median():.1f} min; flagged for gaps {len(o)} (held {o.mins.median():.1f} min, won {100*(o.out>0).mean():.0f} %), others won {100*(z.out[~z.oth]>0).mean():.0f} %; longest silent stretch among flagged, median {o.gap_long.median():.0f} s, ledger gap {int(o.gapb.sum())}')
print('\nlong gaps by day (distinct trades):'); g=D[D.f_gap].groupby('day').size(); print(g[g>=20].to_dict())
# share of the held time that the long gap covers
z=D[D.f_gap]; print('silent stretch as a share of the time held: median',round(100*(z.gap_long/z.hold_s).median(),1),'% ; rows where it is under 5 % of the hold',round(100*((z.gap_long/z.hold_s)<.05).mean(),1),'%')
a=A[A.f_gap]; print('account long gaps:',[(d,t,int(g),round(h)) for d,t,g,h in zip(a.day,a.time_in,a.gap_long,a.hold_s)])
a=A[A.gapb]; print('account ledger gaps:',[(d,t,int(g),round(h)) for d,t,g,h in zip(a.day,a.time_in,a.gap_long,a.hold_s)])
