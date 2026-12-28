"""Agent 25: the ordinary books that never carried the engine's pause mark: chance, or something in the code? Compared with ordinary books' trades of the same days and holding times."""
import hdr, os, sys, numpy as np, pandas as pd
sys.stdout.reconfigure(encoding='utf-8'); os.environ['APEX_PORT']='8925'; sys.path.insert(0,'D:/ApexOptions'); from apex import config
T=pd.read_csv('D:/ApexOptions/docs/194_ALL_RECORDED_TRADES_25DEC.csv',usecols=['session','book','gap','hold_s'],encoding='utf-8-sig',dtype=str); T['m']=(T.gap=='True').astype(float); T['h']=T.hold_s.astype(float)
T=T[~(T.book.str.startswith('conductor')|T.book.isin(['trial_entry','trial_summit','summit_turn']))]; T=T[[not (config.VARIANTS.get(b) or {}).get('council') for b in T.book]]
T['hb']=pd.cut(T.h,[-1,60,180,600,1800,1e9],labels=False); r=T.groupby(['session','hb']).m.mean().rename('p'); T=T.join(r,on=['session','hb'])
g=T.groupby('book').agg(n=('m','size'),marks=('m','sum'),expected=('p','sum'),days=('session','nunique'),hold=('h','median')); z=g[g.marks==0].sort_values('n'); print(z.round(2).to_string()); print(g.loc[[b for b in ('s01_ctl_cash','s01_transmit','s03_recruit','random_entry') if b in g.index]].round(2).to_string()); print('all ordinary books: trades',len(T),'marked',int(T.m.sum()))
