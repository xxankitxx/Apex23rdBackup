import sys; sys.path.insert(0,'D:/ApexOptions/research/sweet50'); from bench import *
P=load(); PRE={}
def pre(books):
    key=frozenset(books) if books else None
    if key in PRE: return PRE[key]
    out=[];past=[]
    for d in P['days']:
        D=P['data'][d];L=[]
        for t,g in D['groups']:
            if t>21600 or (books and not any(r[1] in key for r in g)): continue
            s=S(); s.day,s.t,s.min,s.facts=d,t,t//60,dict(D['facts']); s.sigs=[Sig(r[1],r[2],r[5]) for r in g]
            s.done=D['fin'][:bisect_right(D['os'],t)]; n=bisect_right(D['is'],t-1); a=bisect_right(D['is'],t-901); s.recent=D['ops'][a:n]; s.live=[D['ops'][q] for q in range(n) if D['ends'][q]>t]
            s.spot=D['spot'][:t//60]; s.straddle=D['straddle'][:t//60]; s.past=past; L.append((t,g,s))
        out.append((d,L)); past=past+[(d,dict(D['facts']),D['sum'])]
    PRE[key]=out; return out
def frun(make,books=None):
    pol=make();out={}
    for d,L in pre(books):
        free=-1;mine=[];cap=1.
        for t,g,s in L:
            if t<=free: continue
            s.mine=list(mine);s.pnl=100*(cap-1);a=pol(s)
            if a is None: continue
            k,e=a;r=g[k];x=float(r[3][EI[e]]);o=int(r[4][EI[e]]);mine.append(My(r[1],r[2],e,t,o,x));cap*=1+x/100;free=o
        out[d]=mine
    return out
H1,H2=P['days'][:15],P['days'][15:]
def rep(n,res): return line(n,stat(res))+f" | {stat(res,H1)['score']:+.2f} {stat(res,H2)['score']:+.2f}"
