"""Questions 4 to 6 on the 471 earlier sessions: what holding added after the event, alone and against equal trades. As PLAN.txt.
    The option's seconds are rebuilt from its real one-minute bars, so the moment is right to about a minute, not to a second."""
from b2_bench import X,net,moments,W
from m1_main import boot,rng_
import numpy as np,json,sys
res=np.array([net(t) for t in X]); O={}
def run(I,q):
    """I: numbers of trades of one or both books"""
    out=[]; 
    for bk in sorted({X[i]['book'] for i in I}):
        J=[i for i in I if X[i]['book']==bk]; L=max(len(X[i]['path']) for i in J)+1; P=np.full((len(J),L),np.nan,np.float32)
        for a,i in enumerate(J): p=X[i]['path']; P[a,:len(p)]=p
        e=np.array([X[i]['e'] for i in J]); x=np.array([X[i]['x'] for i in J])*.9985; ln=np.array([len(X[i]['path']) for i in J]); M=[MM[i] for i in J]
        has=np.array([bool(X[i]['opt'] and X[i]['opt']['sup' if q<6 else 'res']) for i in J]); tm=np.array([m[q] if m[q] is not None else 1e9 for m in M])
        for a,i in enumerate(J):
            if not has[a] or tm[a]>1e8: continue
            k=int(tm[a])+1
            if k>=ln[a]-1: continue
            b=P[a,k]*.9985; g=100*(b/(e[a]*1.0007)-1); h=100*(x[a]/b-1)
            c=P[:,k]*.9985; ok=has&(tm>k)&(ln-1>k)&(np.arange(len(J))!=a); gg=100*(c/(e*1.0007)-1); ok&=np.abs(gg-g)<=2
            m=100*(x[ok]/c[ok]-1); out.append((X[i]['day'],h,h-float(m.mean()) if ok.sum()>=3 else np.nan,g,k,int(ok.sum()),i))
    return out
def main():
    global MM
    MM=[moments(t) for t in X]
    for nm,B in (('Both',('apex_edge','spot_orb45')),('Pullback',('apex_edge',)),('Opening range',('spot_orb45',))):
        I=[i for i,t in enumerate(X) if t['book'] in B]; O[nm]={}; alld=sorted({t['day'] for t in X}); ix={d:n for n,d in enumerate(alld)}
        for q in (4,5,6):
            ev=run(I,q); H=[i for i in I if X[i]['opt'] and X[i]['opt']['sup' if q<6 else 'res']]; yes={e[-1] for e in ev}; o={}
            for n2,J in (('yes',[i for i in H if i in yes]),('no',[i for i in H if i not in yes])): o[n2]=dict(trades=len(J),days=len({X[i]['day'] for i in J}),won=int((res[J]>0).sum()),lost=int((res[J]<=0).sum()),avg=round(float(res[J].mean()),2))
            def mean_(c):
                a,b=np.zeros(len(alld)),np.zeros(len(alld)); v=[(e[0],e[c]) for e in ev if e[c]==e[c]]
                for d,z in v: a[ix[d]]+=z; b[ix[d]]+=1
                with np.errstate(all='ignore'): z=np.concatenate([boot(alld,[a,b],lambda Z:Z[0]/Z[1],s) for s in (20,)])
                h=len(alld)//2; r=rng_(z); return dict(n=len(v),mean=round(float(a.sum()/b.sum()),2),r95=r[:2],r6=r[2:4],se=r[4],halves=[round(float(a[:h].sum()/b[:h].sum()),2),round(float(a[h:].sum()/b[h:].sum()),2)],could_see=round(3.48*r[4],1),better=int(sum(z>0 for _,z in v)))
            o['hold_minus_sell']=mean_(1); o['against_equal_trades']=mean_(2); o['gain_when_known']=round(float(np.median([e[3] for e in ev])),1); o['second_when_known']=int(np.median([e[4] for e in ev])); O[nm][q]=o
            print(nm,q,'YES',o['yes'],'NO',o['no'],'\n    holding after it',o['hold_minus_sell'],'\n    against equal trades',o['against_equal_trades'],'| gain when known',o['gain_when_known'],'second',o['second_when_known'],flush=True)
    json.dump(O,open(W+'bench_b.json','w'),indent=1)
if __name__=='__main__': main()
