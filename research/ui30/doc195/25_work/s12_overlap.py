import sys; sys.path.insert(0,'D:/ApexOptions/research/ui30/doc195/25_work'); import hdr
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import pandas as pd
C=pd.read_pickle('cols.pkl.gz'); C['session']=C.session.astype(str); C['key']=C.key.astype(str); C['book']=C.book.astype(str); C['end']=C.t_out.where(C.t_out.notna(),C.t_in+C.hold_s)
g=C.groupby(['session','key','t_in','end']).book.nunique(); print('one purchase and sale in at most',g.max(),'books; in more than one',(g>1).sum(),'of',len(g)); print('rows that are copies',len(C)-len(g),round(100*(len(C)-len(g))/len(C)),'%')
A=C[C.book=='conductor']; o=C[C.book.isin(['apex_edge','spot_orb45','noise_brk','ts_c20_9y'])]; k=set(zip(o.session,o.key,o.t_in)); print('Live account purchases also in the four named books',sum(x in k for x in zip(A.session,A.key,A.t_in)),'of',len(A))
