import hdr, json, sys, collections, math, numpy as np, pandas as pd, os
sys.stdout.reconfigure(encoding='utf-8')
C=pd.read_pickle('cols.pkl.gz'); C['session']=C.session.astype(str); C['key']=C.key.astype(str); C['book']=C.book.astype(str); C['end']=C.t_out.where(C.t_out.notna(),C.t_in+C.hold_s)
print('rows',len(C),'| same purchase and sale once',len(C.drop_duplicates(['session','key','t_in','end'])),'| to the millisecond',len(C.assign(a=C.t_in.round(3),b=C.end.round(3)).drop_duplicates(['session','key','a','b'])),'| same purchase once',len(C.drop_duplicates(['session','key','t_in'])))
tf=C.true_fill.astype(str)=='True'; q=C.qty.astype(float); p=np.where(tf,C.fill_entry,C.entry).astype(float); s=np.where(tf,C.fill_exit,C.exit).astype(float); cap=np.where(C.session<'2026-11-02',3510,1755)
fee=lambda x,r: 1.18*(20*np.ceil(q/cap)+.0003563*x*q)+x*q*r
C['res']=np.where(tf,C.net_rs.astype(float),(s-p)*q-fee(p,.00003)-fee(s,.0015)); U=C.drop_duplicates(['session','key','t_in','end']); print('different trades: lost',int((U.res<0).sum()),'won',int((U.res>0).sum()))
# the day giveback table from the event log
E=json.load(open('events_rows.json')); D=collections.OrderedDict(); [D.setdefault(r['d'],[]).append(r['net']) for r in E]; T=[]
for d,v in D.items():
    c=np.cumsum(v); h=max(0,c.max()); T.append((round(h-c[-1],2),d,round(h,2),round(c[-1],2)))
up=[t for t in T if t[2]>0]; print('days ever above zero',len(up),'ended below the high',sum(t[0]>.005 for t in up),'ended at or below zero',sum(t[3]<=0 for t in up),'| of these in December',sum(t[3]<=0 and t[1]>='2026-12' for t in up),'of',sum(t[1]>='2026-12' for t in T)); print('largest declines from a high above zero:',sorted(up,reverse=True)[:7])
# which books can carry the pause mark at all
os.environ['APEX_PORT']='8925'; sys.path.insert(0,'D:/ApexOptions'); from apex import config
g=pd.read_csv('D:/ApexOptions/docs/194_ALL_RECORDED_TRADES_25DEC.csv',usecols=['book','gap'],encoding='utf-8-sig',dtype=str).groupby('book').gap.agg(n='size',m=lambda x:(x=='True').sum())
g['council']=[bool((config.VARIANTS.get(b) or {}).get('council')) for b in g.index]; g['known']=[b in config.VARIANTS for b in g.index]
z=g[g.m==0]; print('books with trades',len(g),'| never marked',len(z),'| of these council books (their exits never pass the marking code)',int(z.council.sum()),'| not council',z[~z.council].index.tolist(),'| council books that do carry a mark',int((g.council&(g.m>0)).sum()))
