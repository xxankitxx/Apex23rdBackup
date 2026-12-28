"""What happened 60 s before and after; three plain exits; loss split."""
import sys, warnings; warnings.filterwarnings('ignore'); import numpy as np, pandas as pd, glob
sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L
W='D:/ApexOptions/research/loss30/agents/16_work/'; E=pd.concat([pd.read_pickle(f) for f in sorted(glob.glob(W+'ev_*.pkl'))]).reset_index(drop=True); F=L.facts().drop_duplicates('trade').set_index('trade')
E['how']=np.where(E.rnd>0,E.rnd.map({1:'LATER_SAME',2:'x',3:'OPPOSITE',4:'LATER_OPP'}),F.how.reindex(E.trade).values); E['exp']=E.expiry==E.day; E['cost']=F.cost.reindex(E.trade).values; E=E[E.day.isin(L.L30 if len(sys.argv)<2 else L.E16)]
print(E.groupby(['exp','how']).size())
def tab(g,nm,off): return g.groupby('how')[[f'{nm}{o}' for o in off]].mean().rename(columns=lambda c:c[len(nm):])
G=E.copy(); G['how']=G.how.replace({'SMALL_UP':'OTHER_LOSS','UP_5':'OTHER_LOSS','UP_10':'OTHER_LOSS'})
for x in (False,True):
    for nm,t in (('sp','Nifty points, + = trade side'),('fu','future points'),('op','own option %'),('ot','opposite option %'),('iv','volatility points')):
        print('\nEXPIRY' if x else '\nOTHER',t); print(tab(G[G.exp==x],nm,(-60,-30,-15,-5,0,5,10,15,30,45,60)).round(2).to_string())
print('\nplain exits: straight % and average % (real = every distinct buy, random = 4 each)')
for x in (False,True):
    for c in '123':
        for r in (0,1,3,4):
            g=E[(E.exp==x)&(E.rnd==r)]; print('exp' if x else 'oth','exit',c,{0:'real same second',3:'opposite same second',1:'same side later',4:'opposite later'}[r],len(g),'straight %.1f'%(100*((g['c'+c]<=0)&(g['p'+c]<1)).mean()),'lost %.1f'%(100*(g['c'+c]<=0).mean()),'avg %.2f'%g['c'+c].mean())
fc=[c for c in E.columns if c.startswith('b_')]+['iv0','basis','fwdlead']; R=E[E.rnd==0]
print('\nfacts before the buy: middle value, straight / won / random'); print(pd.DataFrame({(x,h):g[fc].median() for (x,h),g in G[G.how.isin(['STRAIGHT','WON','LATER_SAME','LATER_OPP'])].groupby(['exp','how'])}).round(2).to_string())
