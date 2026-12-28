import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']; import bench30 as Q,bench as B,pandas as pd,numpy as np
pd.set_option('display.width',250); pd.set_option('display.max_columns',40)
T=Q.t30(); E=Q.early(); my='t28_ts t28_fill t28_core_fill t28_d46_fill t28_gap_ts t28_ivfall t28_bidpile t28_st20 t28_fwd t28_mh15 t28_tt8 t28_gap'.split()
A=pd.concat([E.assign(per='E'),T.assign(per='T')]); A=A[A.book.isin(my)].copy(); A['kind']=np.where(A.ep_type.eq('SPOT-RETEST-FILL'),'fill',np.where(A.ep_type.eq('SPOT-PULLBACK'),'pb','ret'))
A['gross']=A.ret; A['mid2']=(A.exit/A.mid-1)*100
print(A.groupby(['book','kind','per']).agg(n=('cost','size'),days=('day','nunique'),lost=('cost',lambda v:(v<=0).sum()),gross=('ret','mean'),net=('cost','mean'),med=('cost','median'),hold=('hold_min','median'),pk=('peak_bid','median')).round(2).to_string())
A['r']=A.reason.str.extract(r'^([A-Z_\-]+)')[0]
print(A[A.per=='T'].pivot_table(index='r',columns='book',values='cost',aggfunc=['size','mean']).round(1).to_string())
print(pd.DataFrame({b:Q.daily(A[(A.book==b)&(A.per=='T')]) for b in my}).round(1).reindex(Q.L30).to_string())
g=A[A.per=='T']; key=['day','rr','strike']; 
n=g.drop_duplicates(['day','rr','strike','t_in']); print('distinct trades',len(n), 'dte',g.dte.value_counts().to_dict())
