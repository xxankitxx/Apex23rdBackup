import sys; sys.path[:0]=['D:/ApexOptions/research/loss30','D:/ApexOptions/research/loss30/agents/01_work']; import tools as L,numpy as np,pandas as pd
from feat import feat,leg
BK=['apex_edge','edge_bracket_only','edge_gate_only','edge_gate_trail','spot_pb45','edge_breakout','spot_pb45_r002']
F=L.facts(); F=F[F.book.isin(BK)&F.day.isin(L.ALL)]; out=[]
for d,g in F.groupby('day'):
    D=L.B.day(d); o=900; sp=pd.Series(D.spot[o:].astype(float)).replace(0,np.nan).ffill().bfill().values
    for r in g.itertuples():
        t=r.t_in-(0 if r.fill_delay!=r.fill_delay else r.fill_delay); i=D.sec(t)-o; k=L.B.key(r); P=D.ltp[D.ix[k]][o:].astype(float)
        if r.ep_type=='SPOT-PULLBACK': q=feat(sp,i,P,r.delta,r.entry); q['leg']=leg(sp,q['ext'],q['d'],i)
        else: q={}
        q.update(Index=r.Index,i=i); out.append(q)
X=pd.DataFrame(out).set_index('Index'); F=F.join(X); F.to_pickle('D:/ApexOptions/research/loss30/agents/01_work/real.pkl')
y=F[F.ep_type=='SPOT-PULLBACK']; print(len(F),len(y),F.ep_type.value_counts().to_dict()); print('side agrees',((y.d>0)==(y.rr=='CE')).mean())
w=y.why.str.extract(r'(\d+)-pt impulse ([\d.]+) -> ([\d.]+) pulled back (\d+)').astype(float); print('R diff',(w[0]-y.R).abs().describe().round(2).to_dict(),'f',(w[3]/100-y.f).abs().median())
