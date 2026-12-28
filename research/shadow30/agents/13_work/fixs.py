import re,pandas as pd,sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import bench30 as Q
src=open('rules.py').read(); ns={'re':re,'np':__import__('numpy')}; exec("SB='s01_transmit s01_ctl_cash s01_ctl_sfut s03_recruit'.split()\n"+src[src.index('def stren'):src.index("ALL['strn']")],ns)
A=pd.read_pickle('ALL.pkl'); T=pd.concat([Q.early(),Q.t30()])[['day','book','t_in','strike','why']]; T['s']=T.t_in.round().astype(int)
m=A.day>=Q.L30[0]; print('before, last 30',A[m&(A.book!='random_entry')].strn.notna().mean(), 'bench why',T.why.notna().mean()); print(T[T.book=='s03_recruit'].why.head(2).tolist())
A=A.drop(columns='why').merge(T[['day','book','t_in','why']],on=['day','book','t_in'],how='left'); A['strn']=[ns['stren'](r) for r in A.itertuples()]
m=A.day>=Q.L30[0]; print('after',A[m&(A.book!='random_entry')].groupby('book').strn.apply(lambda v:v.notna().mean()).to_dict()); print(A[m].groupby('book').strn.quantile([.5,.75,.9]).unstack().round(3)); A.to_pickle('ALL.pkl')
