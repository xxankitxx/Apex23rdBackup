# 17's refusal rule (ask rose since the signal) and 18's one-second wait, own code. part arg
import sys,json,numpy as np,pandas as pd
sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L
W='D:/ApexOptions/research/loss30/agents/30_work/'; F=L.facts(); F=F[(F.period=='last30')&~F.book.str.startswith(('conductor','trial_'))]; R=[];Y=[]
for d in L.L30:
    b=json.loads(open(f'D:/ApexOptions/data/paper/{d}.json','rb').read()); b=b.get('books',b); T={}
    for k,v in b.items():
        if isinstance(v,dict):
            for t in v.get('trades',[]):
                if t.get('t_in') and t.get('trigger_t'): T[(k,round(t['t_in'],2))]=t['trigger_t']
    D=L.B.day(d); g=F[F.day==d]
    for t in g.itertuples():
        k=D.ix.get(L.B.key(t)); q=T.get((t.book,round(t.t_in,2)))
        if k is None or not q: continue
        i=int(q)-D.base; R.append((d,t.trade,t.cost,t.ask/D.ask[k,i]*100-100))
    # put-call parity: forward = middle over other strikes of (strike + C - P); fair ask = other side's middle +- (forward - strike)
    M=(D.bid+D.ask)/2; 
    for t in g.drop_duplicates('trade').itertuples():
        i=int(t.t_in)-D.base; e=t.expiry; k=D.ix.get(L.B.key(t))
        if k is None or not t.t_out-t.t_in>2: continue
        fw=[]
        for K in range(int(t.strike)-300,int(t.strike)+301,50):
            if K==int(t.strike): continue
            c,p=D.ix.get(f'NIFTY|OPT|{e}|{K}|CE'),D.ix.get(f'NIFTY|OPT|{e}|{K}|PE')
            if c is not None and p is not None and D.age[c,i]<=5 and D.age[p,i]<=5: fw.append(K+M[c,i]-M[p,i])
        o=D.ix.get(f"NIFTY|OPT|{e}|{int(t.strike)}|{'PE' if t.rr=='CE' else 'CE'}")
        if o is None or not fw or not D.age[o,i]<=5: continue
        f=np.median(fw); fair=M[o,i]+(f-t.strike if t.rr=='CE' else t.strike-f); a=D.ask[k,i]
        if fair>5: Y.append((d,e==d,(a/fair-1)*100,(a/D.ask[k,i+1]-1)*100,t.book))
R=pd.DataFrame(R,columns='day trade c up'.split()).drop_duplicates('trade')
for x in (1,2,3): q=R[R.up>=x]; print('ask up',x,'% since signal',len(q),'days',q.day.nunique(),'lost',(q.c<=0).sum(),'won',(q.c>0).sum(),'avg',round(q.c.mean(),2))
print('all',len(R),'fill over signal ask avg',round(R.up.mean(),3))
Y=pd.DataFrame(Y,columns='day exp gap s1 book'.split()); print(len(Y),'share with gap>=.5',round((Y.gap>=.5).mean(),3))
Y['bin']=pd.cut(Y.gap,[-99,0,.5,1,99]); print(Y.groupby(['exp','bin'],observed=True).s1.agg(['size','mean']).round(3)); q=Y[Y.gap>=.5]; m=q.groupby(['exp','day']).s1.mean(); print((m>0).groupby('exp').agg(['sum','size'])); print('live books changed',q[q.book.isin(['apex_edge','spot_orb45'])].shape[0])
