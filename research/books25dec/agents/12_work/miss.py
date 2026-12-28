"""Was a premium limit ever crossed for 3 seconds running with no stop?"""
import sys,re,warnings;warnings.simplefilter('ignore');sys.path.insert(0,'D:/ApexOptions/research/books25dec');import bench as B,numpy as np,pandas as pd
R=pd.read_pickle('rec.pkl');R=R[R.day.isin(B.days())&R.t_out.notna()];n=0;o=[]
for d,g in R.groupby('day'):
    D=B.day(d)
    for r in g.itertuples():
        b=r.book
        if re.match(r't28|lvl_trail|edge_gate_trail',b): L,s=(7 if r.fill else 10),'l'
        elif b in('apex_edge','edge_bracket_only','edge_breakout','spot_ft_prem10'): L,s=10,'l'
        elif b.startswith('spot_orb45') and d>='2026-12-01': L,s=10,'l'
        elif 'c20_' in b: L,s=15,'b'
        else: continue
        k=D.ix.get(r.key);i=D.sec(r.t_in);j=D.sec(r.t_out)
        if k is None or j-i<5 or i<60: continue
        n+=1;P=((D.ltp if s=='l' else D.bid)[k][i+1:j-2]/r.entry-1)*100;u=P<=-L-.3;c=u[2:]&u[1:-1]&u[:-2]
        if c.any(): o.append((d,b,r.key[-8:],round(r.entry,2),int(np.argmax(c)),j-i,round(P.min(),1),round(r.ret_pct,1),str(r.reason)[:45],round(float(r.t_in)),int(u.sum())))
X=pd.DataFrame(o,columns='day book key entry first held low ret reason t_in secs_under'.split());print(n,'trades checked, limit passed 3 s running without a sale',len(X),'distinct',len(X.drop_duplicates(['day','key','t_in'])));print(X.drop_duplicates(['day','key','t_in']).to_string())
