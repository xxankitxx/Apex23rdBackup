"""Corrections fitted on the October and November days only; the choice is made by leaving out one week at a time. December is not read here."""
from core import *
import datetime as dt,json,sys,time
def cut(D,m):return {k:(v[m] if isinstance(v,np.ndarray) and len(v)==len(m) else v) for k,v in D.items()}
def grid(f,r,m,lo,hi,n=9,rounds=4):
    """The number with the smallest mean size of error, by a grid made finer each round."""
    if m.sum()<50:return 0.
    for _ in range(rounds):
        g=np.linspace(lo,hi,n);e=[np.mean(np.abs(r[m]-f(b,m))) for b in g];i=int(np.argmin(e));s=(hi-lo)/(n-1);lo,hi=g[i]-s,g[i]+s
    return float(g[i])
def make(D,x):
    up=x>0;ex=D['exp'];d=D['delta']*x;r=D['real']
    C={}                                                                        # rows cut once per mask
    def sub(m):
        k=m.tobytes()
        if k not in C:C[k]=(cut(D,m),x[m])
        return C[k]
    vol=lambda b,m:k0(sub(m)[0],sub(m)[1],b);sc=lambda b,m:d[m]*b;mv=lambda b,m:k0(sub(m)[0],sub(m)[1]*b)
    V=lambda m,w=3e-4:grid(vol,r,m,-w,w)
    return {'K0':(lambda m:[],lambda p:k0(D,x)),
       'K1':(lambda m:[V(m)],lambda p:k0(D,x,p[0])),
       'K2':(lambda m:[V(m&ex,9e-4),V(m&~ex)],lambda p:k0(D,x,np.where(ex,p[0],p[1]))),
       'K3':(lambda m:[V(m&ex&up,9e-4),V(m&ex&~up,9e-4),V(m&~ex&up),V(m&~ex&~up)],lambda p:k0(D,x,np.where(ex,np.where(up,p[0],p[1]),np.where(up,p[2],p[3])))),
       'K4':(lambda m:[grid(sc,r,m,.5,1.6)],lambda p:d*p[0]),
       'K5':(lambda m:[grid(sc,r,m&up,.5,1.6),grid(sc,r,m&~up,.5,1.6)],lambda p:d*np.where(up,p[0],p[1])),
       'K6*':(lambda m:[grid(mv,r,m,.7,1.5)],lambda p:k0(D,x*p[0]))}            # * added after the fit days were seen, before December
if __name__=='__main__':
    t0=time.time();y=sys.argv[1];D0=table(False);x0=D0[y+'1']-D0[y];G=groups(D0,x0);D=cut(D0,G['20']|G['40']);x=D[y+'1']-D[y];r=D['real']
    wk=np.array([dt.date.fromisoformat(d).isocalendar()[1] for d in D['names']])[D['day']];al=np.ones(len(r),bool)
    print('move on',{'S':'the index','Fs':'the forward'}[y],'| looks',len(r),'| weeks',len(np.unique(wk)),'| days',len(np.unique(D['day'])))
    for k,v in ways(D,x).items():print(f"  {k:20s} mean size {np.mean(np.abs(r-v)):.3f}   mean {np.mean(r-v):+.3f}")
    best,out={},{}
    for k,(fit,say) in make(D,x).items():
        p=fit(al);cv=np.full(len(r),np.nan)
        for w in np.unique(wk):
            o=wk==w;cv[o]=say(fit(~o))[o]
        best[k]=float(np.mean(np.abs(r-cv)));out[k]=p;print(f"  {k:4s} left-out-week mean size {best[k]:.3f}   mean {np.mean(r-cv):+.3f}   numbers {np.round(p,7).tolist()}",round(time.time()-t0,1),flush=True)
    print('  within 2 % of the best:',[k for k in best if best[k]<=1.02*min(best.values())]);json.dump(dict(numbers=out,left_out=best),open(f'fit_{y}.json','w'),indent=1)
