"""R3 watch the bid, R4 two seconds running: brackets replayed from the tape for the books whose whole exit is a bracket."""
import sys,warnings;warnings.simplefilter('ignore');sys.path.insert(0,'D:/ApexOptions/research/books25dec');import bench as B,numpy as np,pandas as pd
R=pd.read_pickle('rec.pkl');R=R[R.day.isin(B.days())&R.t_out.notna()].copy();G={'Pullback+bracket':(['apex_edge'],['edge_bracket_only','edge_breakout'],20,10,1800),'ft_prem10':(['spot_ft_prem10'],[],10,10,99999)}
odd=set(sorted(B.days())[::2])
def ex(l,b,T,S,H,m):
    n=min(len(l),H);l=l[:n+1];b=b[:n+1];tg=np.flatnonzero(l>=T);u=(b if m=='bid' else l)<=-S
    if m=='two': u=u&np.r_[False,u[:-1]]
    if m=='three': u=u&np.r_[False,u[:-1]]&np.r_[False,False,u[:-2]]
    st=np.flatnonzero(u);a=tg[0] if len(tg) else 10**9;c=st[0] if len(st) else 10**9;t=min(a,c)
    if t>=len(l): t=len(l)-2;w='TIME'
    else: w='STOP' if c<=a else 'TARGET'
    t=min(t+1,len(l)-1);return l[t]-.51,b[t]-.51,w
for n,(a,b2,T,S,H) in G.items():
  for nm,bk in ((n+' live book',a),(n+' with sisters',a+b2)):
    if nm.endswith('sisters') and not b2: continue
    x=R[R.book.isin(bk)].copy();x['ti']=x.t_in.round();x['to']=x.t_out.round();x=x.drop_duplicates(['day','key','ti']);o=[]
    for d,g in x.groupby('day'):
        D=B.day(d)
        for r in g.itertuples():
            k=D.ix.get(r.key);i=D.sec(r.t_in)
            if k is None or not 60<i<B.N-200: continue
            e=(21600 if r.dte_in>-1 else 0);z=slice(i+1,max(i+3,e+1));l=(D.ltp[k][z]/r.entry-1)*100;b=(D.bid[k][z]/r.entry-1)*100
            q=dict(day=d,own=r.ret_pct-.51)
            for m in('last','bid','two','three'): q[m],q[m+'_b'],q[m+'_w']=ex(l,b,T,S,H,m)
            o.append(q)
    Q=pd.DataFrame(o);print('==',nm,'trades',len(Q),'days',Q.day.nunique(),'record mean %.2f, copy %.2f, same side %.0f%%'%(Q.own.mean(),Q['last'].mean(),((Q.own>0)==(Q['last']>0)).mean()*100))
    for m in('bid','two','three'):
        g=Q[m]-Q['last'];h=g.abs()>.01;sv=((Q['last']<=0)&(Q[m]>0)).sum();ls=((Q['last']>0)&(Q[m]<=0)).sum()
        print(f"  {m:6} changed {h.sum():4} gain {g.sum():+7.1f} (odd {g[Q.day.isin(odd)].sum():+.1f}, even {g[~Q.day.isin(odd)].sum():+.1f}) at bid {(Q[m+'_b']-Q['last_b']).sum():+.1f} | stop became winner {sv}, winner became loser {ls} | deeper by >1: {(g<-1).sum()} better by >1: {(g>1).sum()} worst {Q[m].min():.1f} vs {Q['last'].min():.1f}")
