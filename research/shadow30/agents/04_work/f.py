"""Idea F: which entry on which kind of day, from the recorded trades."""
import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import bench30 as Q, pandas as pd
for per,T in(('30',Q.t30()),('early',Q.early())):
    pb,bo,du=(T[T.book==b] for b in('spot_pb45','spot_dc12_t12','spot_dual')); z=lambda x:x[x.dte==0]; n=lambda x:x[x.dte>0]
    print(per,'expiry days',du[du.dte==0].day.nunique()); 
    for a,x in(('dual expiry',z(du)),('pullback expiry',z(pb)),('breakout expiry',z(bo)),('dual other',n(du)),('pullback other',n(pb)),('breakout other',n(bo))): print('  ',a,{k:(float(v) if hasattr(v,'item') else v) for k,v in Q.card(x).items()})
    for nm,new in(('F1 pullback always',pb),('F2 retest always',bo),('F3 swapped',pd.concat([z(pb),n(bo)]))):
        j=Q.judge(du,new); print(nm,{k:j[k] for k in j if k not in('old','new')})
        if per=='30': new.assign(s=nm).to_pickle(f'D:/ApexOptions/research/shadow30/agents/04_work/{nm[:2]}.pkl')
