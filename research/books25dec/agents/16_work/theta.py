import pandas as pd,numpy as np,math
from scipy.stats import norm
def bs(F,K,T,iv,c):
    s=iv*math.sqrt(T); d=(math.log(F/K)+s*s/2)/s; p=F*norm.cdf(d)-K*norm.cdf(d-s); return p if c else p-F+K
F,K,iv=25400,25400,.13
for mins in(300,120,60):
    T=mins/(365*1440); real=bs(F,K,T-1/(365*1440),iv,1)-bs(F,K,T,iv,1); th=-F*norm.pdf(iv*math.sqrt(T)/2)*iv/(2*math.sqrt(T))/365/375; print(mins,'min left: model price really falls',round(real,3),'a minute; engine says',round(th,3),'x',round(th/real,2))
o=pd.read_pickle('gate.pkl'); R=o[o.book=='edge_bracket_only'].copy(); A=o[o.book=='apex_edge']
R['taken']=[((A.day==r.day)&(A.rr==r.rr)&((A.i-r.i).abs()<=3)).any() for r in R.itertuples()]
R=R[R.day>='2026-10-28']; R['dte0']=R.ep=='SPOT-RETEST'; R['r2']=R.ratio*np.where(R.dte0,1440/375,1); R['net']=R.ret-.51
for x,g in R.groupby('dte0'):
    print('expiry' if x else 'normal',len(g),'taken',g.taken.sum(),round(g[g.taken].net.mean(),2),'| refused',(~g.taken).sum(),round(g[~g.taken].net.mean(),2))
g=R[R.dte0&~R.taken]; f=g[g.r2>=.5]; print('expiry refusals that pass on the right clock',len(f),'of',len(g),'days',f.day.nunique(),'net',f.net.mean(),'win',(f.net>0).mean(),'still refused',g[g.r2<.5].net.mean(),(g.r2<.5).sum()); print(f.groupby('day').net.agg(['size','sum','mean']).round(2).to_string())
