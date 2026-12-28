import sys;sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import bench30 as Q,pandas as pd,numpy as np,glob
V=pd.concat([pd.read_csv(f).assign(agent=int(f.replace('\\','/').split('/')[-2][:2])) for f in sorted(glob.glob('D:/ApexOptions/research/shadow30/agents/*_work/books.csv'))])
V.to_csv('all_verdicts.csv',index=False)
print(V.verdict.value_counts().to_dict(),len(V),V.book[V.book.duplicated()].tolist())
T=Q.t30(); print(list(T.columns),len(T),T.day.nunique())
T['k']=T.expiry.astype(str)+'|'+T.strike.astype(str)+'|'+T.rr
ver=dict(zip(V.book,V.verdict)); ag=dict(zip(V.book,V.agent))
print('in trades not in verdicts',sorted(set(T.book)-set(ver)),'verdict no trades',sorted(set(ver)-set(T.book)))
G={b:x for b,x in T.groupby('book')}
idx={}
for b,x in G.items():
    d={}
    for r in x.itertuples(): d.setdefault((r.day,r.k),[]).append((r.t_in,r.t_out,r.cost))
    idx[b]=d
def ov(a,b):
    n=s=0
    for r in G[a].itertuples():
        c=[z for z in idx[b].get((r.day,r.k),[]) if abs(z[0]-r.t_in)<=3]
        if c: n+=1; s+=any(abs(z[1]-r.t_out)<=3 for z in c)
    return n,s
rows=[]
allb=[b for b in G if b in ver]
for a in allb:
    N=len(G[a]);o=[]
    for b in allb:
        if a!=b and not (b.startswith(('conductor','trial')) and not a.startswith(('conductor','trial'))):
            n,s=ov(a,b); o.append((n,s,b))
    o.sort(reverse=True)
    k=[z for z in o if ver[z[2]]!='RETIRE'][:2]; r=[z for z in o if ver[z[2]]=='RETIRE'][:1]
    # union over all kept
    f=lambda z:f"{z[2]} {100*z[0]//N}/{100*z[1]//N}"
    u=0
    kept=[b for b in allb if ver[b]!='RETIRE' and b!=a and not b.startswith(('conductor','trial'))]
    for q in G[a].itertuples():
        u+=any(abs(z[0]-q.t_in)<=3 for b in kept for z in idx[b].get((q.day,q.k),[]))
    c=G[a].cost
    rows.append(dict(book=a,agent=ag[a],verdict=ver[a],n=N,lost=int((c<=0).sum()),avg=round(c.mean(),2),kept1=f(k[0]),kept2=f(k[1]),ret1=f(r[0]),any_kept=100*u//N))
R=pd.DataFrame(rows).sort_values(['agent','book']); R.to_csv('overlap.csv',index=False)
pd.set_option('display.width',250,'display.max_rows',300,'display.max_colwidth',60)
print(R[R.verdict=='RETIRE'].to_string(index=False)); print(R[R.verdict!='RETIRE'][['book','agent','verdict','n','avg','kept1','ret1']].to_string(index=False))
