import sys; sys.path.insert(0,'D:/ApexOptions/research/ui30/doc195/25_work'); import hdr
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import pandas as pd, sys
sys.stdout.reconfigure(encoding='utf-8'); os.environ['APEX_PORT']='8925'; sys.path.insert(0,'D:/ApexOptions'); from apex import config
T=pd.read_csv('D:/ApexOptions/docs/194_ALL_RECORDED_TRADES_25DEC.csv',usecols=['session','book','key','t_in','gap'],encoding='utf-8-sig',dtype=str); T['m']=T.gap=='True'
T['acct']=T.book.str.startswith('conductor')|T.book.isin(['trial_entry','trial_summit','summit_turn']); T['coun']=[bool((config.VARIANTS.get(b) or {}).get('council')) for b in T.book]
S=T[~T.acct&~T.coun].groupby(['session','key','t_in']).m.any().rename('src_m'); A=T[T.acct].join(S,on=['session','key','t_in'])
print('account rows',len(A),'| their purchase is in an ordinary book that was marked',int((A.src_m==True).sum()),'| of these marked in the account too',int(((A.src_m==True)&A.m).sum()))
g=T.groupby('book').agg(n=('m','size'),m=('m','sum'),acct=('acct','first'),coun=('coun','first')); z=g[g.m==0]
print('never marked',len(z),'council',int(z.coun.sum()),'accounts',int(z.acct.sum()),'ordinary',z[~z.coun&~z.acct][['n']].to_dict()['n']); print('accounts that were marked at least once',g[g.acct&(g.m>0)].m.to_dict())
