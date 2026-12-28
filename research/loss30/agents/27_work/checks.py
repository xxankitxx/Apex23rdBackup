import pandas as pd,glob,numpy as np;pd.set_option('display.width',260,'display.max_columns',40)
R=pd.read_pickle('rep.pkl'); R['k']=R.idea+R.x.astype(str)
print(R[R.verdict=='LEAD'][['book','k','n','lost','rs','last30','ci_last30','odd','even','g_odd','g_even','early','wb_last30','r_last30','worst_last30','worst_early','two','two_a','two_b','ci_two','n2','lost2','rs2']].round(2).to_string())
Q=R[R.idea!='0']
for g,s in (('A-D','ABCD'),('E-H','EFGH')):
    q=Q[Q.idea.isin(list(s))]; t=q[q.two.notna()]; print(g,'settings',len(q),'better than old same swings last30',(q.x_last30>0).sum(),'| two years n',len(t),'own above zero',(t.two>0).sum(),'x>0',(t.x_two>0).sum(),'beats random times',(t.r_two>0).sum()); print(' above zero in two years', [(b,k,round(v,2),c) for b,k,v,c in t[t.two>0][['book','k','two','ci_two']].values])
T=pd.concat(pd.read_pickle(f) for f in glob.glob('tr_tape*.pkl')); T['k']=T.idea+T.x.astype(str); T['fee']=T.gross*65-T.rs_lot
print(T[T.book.isin(['apex_edge','c20_9y','spot_dc12_t12'])&T.idea.isin(list('0ABCD'))].groupby(['book','k'])[['fee','lots']].mean().round(1).unstack(0).to_string())
Dt=pd.concat(pd.read_pickle(f) for f in glob.glob('day_tape*.pkl')); D=sorted(Dt.day.unique())[-30:]
for b,k in R[R.verdict=='LEAD'][['book','k']].values:
    q=Dt[(Dt.book==b)&(Dt.idea==k[0])&(Dt.x==k[1:])&Dt.day.isin(D)]; q0=q[q.kind=='real']; s=q0[q0.draw==0].set_index('day').pct; print(b,k,'best days',s.nlargest(3).round(0).to_dict(),'random draws',(q[q.kind=='rand'].groupby('draw').pct.sum()/30).round(1).tolist(),'5 s later',round(q0[q0.draw==5].pct.sum()/30,1))
D2=pd.concat(pd.read_pickle(f) for f in glob.glob('tr_two*.pkl')); D2['k']=D2.idea+D2.x.astype(str); q=D2[D2.idea.isin(list('CDFG'))]; print(q.nsmallest(4,'rs_lot')[['book','k','day','exp','rs_lot','pct','lots']])
q=D2[(D2.book.isin(['apex_edge','c20_9y','orb_right']))&D2.idea.isin(list('DG'))]; print(q.groupby(['book','k']).rs_lot.min().unstack().round(0).to_string()); print(T[T.book.isin(['apex_edge','c20_9y','orb_right'])&T.idea.isin(list('DG'))].groupby(['book','k']).rs_lot.min().unstack().round(0).to_string())
