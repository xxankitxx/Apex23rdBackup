import sys; sys.path.insert(0,"D:/ApexOptions/research/sweet50/agent_record")
from lib import *
def P_(f,**k): return lambda: Panel(f,**k)
M=[]
def add(n,f,**k): M.append(dict(name=n,how="",make=P_(f,**k)))
def score(g,need=.5,k=2,fams=True,quiet=8,floor=0):
    def f(past,facts):
        D=days(past); return top({b:g(D[b]) for b in pool(past,need,quiet)},k,fams,floor)
    return f
A=np.array
g=dict(
 mean=np.mean, last5=lambda x:np.sum(x[-5:]), won=lambda x:np.mean(A(x)>0)-.5+np.mean(x)/1e4, worst=lambda x:200+min(x) if np.mean(x)>0 else -1,
 median=np.median, decay=lambda x:np.average(x,weights=.8**np.arange(len(x))[::-1]), sharpe=lambda x:np.mean(x)/(np.std(x)+5),
 capped=lambda x:np.mean(np.minimum(x,30))-5*np.mean(A(x)<0), trimmed=lambda x:np.mean(sorted(x)[1:-1]),
 halves=lambda x:min(np.mean(x[:len(x)//2]),np.mean(x[len(x)//2:])), lowvar=lambda x:200-np.std(x) if np.mean(x)>0 and np.mean(A(x)>0)>=.5 else -1)
for n in g:
    for k in (1,2,4): add(f"{n} k{k}",score(g[n],k=k))
def core(gn,k):
    f=score(g[gn],k=k)
    return lambda p,fa: PAIR+[b for b in f(p,fa) if b not in PAIR]
for n in ("mean","capped","won","median"): add(f"pair+{n} 1",core(n,1)); add(f"pair+{n} 2",core(n,2))
MECHS=M
for e in ("sell +5","sell +10","sell +20","wait for +5, stop -30","stop -10","sell +10, stop -10"):
    M.append(dict(name="PAIR "+e,how="",make=lambda e=e:Panel(None,warm=999,exit=e)))
    M.append(dict(name="PAIR one trade "+e,how="",make=lambda e=e:Panel(None,warm=999,exit=e,maxn=1)))
