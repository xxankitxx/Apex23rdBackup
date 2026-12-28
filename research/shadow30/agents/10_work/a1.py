import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']; import bench30 as Q, bench as B, pandas as pd
import datetime as dt
bk="m1.5_s0.4 m1.5_s0.5 m1.5_s0.6 m2.0_s0.4 m2.0_s0.5 m2.0_s0.6 m2.5_s0.4 m2.5_s0.5 m2.5_s0.6 gap3_s0.4 gap5_s0.4 m2.0_s0.5_bookexit m2.0_s0.5_ivinterp m2.0_s0.5_novol m2.0_s0.5_trend m2.0_s0.5_d20 m2.0_s0.5_tvfast m1.5_s0.4_r002 gap3_s0.4_r002 m1.5_s0.4_r003 gap3_s0.4_r003".split()
A=B.trades(); A['cost']=A.real_net; print('no cost/t_out rows',A[A.book.isin(bk)&(A.cost.isna()|A.t_out.isna())][['day','book','t_in','t_out','cost']].to_string())
T=pd.concat([Q.t30(),Q.early()]); T=T[T.book.isin(bk)].copy(); T['per']=T.day.isin(Q.L30).map({True:'L30',False:'E16'})
T['ts']=T.t_in.map(lambda x:dt.datetime.fromtimestamp(x).strftime('%H:%M:%S')); T['to']=T.t_out.map(lambda x:dt.datetime.fromtimestamp(x).strftime('%H:%M:%S'))
L=T[T.per=='L30']
print('days per book',A[A.book.isin(bk)].groupby('book').day.agg(['min','max']))
sig={b:frozenset(zip(g.day,g.rr,g.strike,g.t_in.round(1),g.t_out.round(1))) for b,g in L.groupby('book')}
sig0={b:frozenset(zip(g.day,g.rr,g.strike,g.t_in.round(1),g.t_out.round(1))) for b,g in T.groupby('book')}
gr={}
for b in bk: gr.setdefault(sig[b],[]).append(b)
print('L30 groups');[print(len(k),v) for k,v in gr.items()]
gr={}
for b in bk: gr.setdefault(sig0[b],[]).append(b)
print('ALL46 groups');[print(len(k),v) for k,v in gr.items()]
al=L.drop_duplicates(['day','rr','strike','t_in','t_out']); en=L.drop_duplicates(['day','rr','strike','t_in'])
print('rows',len(L),'distinct trades',len(al),'distinct entries',len(en),'days',L.day.nunique())
for c in ('m2.0_s0.4','m2.0_s0.5'):
    print(c,'diff vs others',{b:(len(sig[b]-sig[c]),len(sig[c]-sig[b])) for b in bk})
pd.set_option('display.width',250)
x=al.sort_values('t_in'); x['books']=[' '.join(sorted(b.replace('m2.0_s0.5','X') for b in L[(L.day==r.day)&(L.t_in==r.t_in)&(L.t_out==r.t_out)&(L.strike==r.strike)&(L.rr==r.rr)].book)) for r in x.itertuples()]
print(x[['day','ts','to','rr','strike','dte','entry','exit','cost','peak_bid','low_bid','spread_pct','reason','regime','ep_type','prem60','books']].round(2).to_string(max_colwidth=60))
