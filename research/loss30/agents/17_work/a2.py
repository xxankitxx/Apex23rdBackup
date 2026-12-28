import sys,numpy as np,pandas as pd,re
F=pd.read_pickle('D:/ApexOptions/research/loss30/agents/17_work/x.pkl'); pd.set_option('display.width',250); pd.set_option('display.max_columns',40); pd.set_option('display.max_colwidth',60)
F['clock']=pd.to_datetime(F.t_in+19800,unit='s').dt.strftime('%H:%M:%S')
c9=[b for b in F.book.unique() if b.endswith('c20_9y')]
y=F[F.book.isin(c9)&(F.volup>3.5)]; print(y[['day','clock','book','iv_atm','iv_med','volup','cost','why']].drop_duplicates(['day','clock']).to_string())
r=F[F.book.str.contains('t28_|lvl_trail_r')].sort_values('t_in')
out=[]
for (d,b),g in r.groupby(['day','book']):
    g=g.to_dict('records')
    for p,q in zip(g,g[1:]):
        if p['rr']==q['rr'] and q['trig_t']-p['t_out']<=1800 and re.search('TRAIL|LOCK',str(p['reason'])) and q['trigger_ltp']>=p['exit']: out.append((d,b,p['clock'],p['strike'],p['reason'],p['exit'],q['clock'],q['strike'],q['trigger_ltp'],round(q['trig_t']-p['t_out']),q['cost'],q['ep_type']))
print(pd.DataFrame(out).to_string())
T=F[F.period=='last30']; u=T.drop_duplicates('trade')
n=T.groupby('trade').book.agg(['size','first'])
S=u[(u.cost<=0)].sort_values('slip_pct',ascending=False).copy(); S['who']=S.trade.map(T.groupby('trade').book.agg(lambda s:','.join(s.iloc[:4])+f' ({len(s)})')); 
q=S.drop_duplicates(['day','strike','rr','trig_t']).head(26)
cols=['day','clock','strike','rr','who','trigger_ltp','s_bid','s_ask','pay','fill_delay','maxgap','slip_pct','move','prem60','dip60','peak_bid','cost']
pd.set_option('display.max_colwidth',90); print(q[cols].round(2).to_string())
print('top 100 slips all',u.nlargest(100,'slip_pct').cost.agg(['mean',lambda s:(s<=0).sum()]).round(2).to_dict())
