import sys; sys.path.insert(0,'.'); sys.path.insert(0,'agent_price'); from bench import *; from feat import *
import pickle
P=load(); T=[]; c={}
for h,d in enumerate(P['days']):
    D=P['data'][d]
    for r in D['rows']:
        if r[0]>21600: continue
        k=(d,r[0]//60,r[2])
        if k not in c: m=r[0]//60; c[k]=feats(D['spot'][:m],D['straddle'][:m],r[2],m,D['facts']['gap'])
        T.append((h,r[1],r[0],r[2],np.asarray(r[3],float),c[k]))
G={'L':['c20_9s'],'L2':['c20_9y','c20_9v','c20_9s','c20_9e','c20_8x','c20_9h'],'A':['apex_edge'],'A2':['apex_edge','edge_gate_trail','edge_gate_only','edge_bracket_only'],'O':['spot_orb45'],'P':['spot_pb45'],'T':['t28_core','lvl_trail_rx','t28_tt8'],'M':['m2.0_s0.5','sq_expand','ch_break','noise_brk'],'DU':['spot_dual','spot_dual_lvl'],
}
base=[b for b in {t[1] for t in T}]
G['ALL']=base
if __name__=='__main__':
  ks=sorted({k for t in T for k in t[5]})
  for gn in (sys.argv[1:] or ['L2','A2','P','T','M']):
    S_=[t for t in T if t[1] in G[gn]]; print('\n==',gn,len(S_)); O=[]
    for k in ks:
        X=[(t[5].get(k,np.nan),t[4][0],t[4][EI['sell +10']],t[0]) for t in S_]; X=np.array([x for x in X if np.isfinite(x[0])])
        if len(X)<30: continue
        q=np.quantile(X[:,0],[1/3,2/3]); a=np.digitize(X[:,0],q)
        s='';hv=[]
        for i in range(3):
            z=X[a==i]; s+=f" | {len(z):4d} {z[:,1].mean():+5.2f} {100*(z[:,1]>0).mean():3.0f}% s10 {z[:,2].mean():+5.2f}" if len(z) else ' | -'
        for H in (X[:,3]<15,X[:,3]>=15):
            u,w=X[(a==0)&H],X[(a==2)&H]; hv.append((w[:,2].mean()-u[:,2].mean()) if len(u) and len(w) else 0)
        O.append((min(map(abs,hv)) if hv[0]*hv[1]>0 else 0,f"{k:12} q {q[0]:+7.2f} {q[1]:+7.2f}{s} | hi-lo s10 halves {hv[0]:+.1f} {hv[1]:+.1f}"))
    for o in sorted(O,reverse=True): print(o[1])
