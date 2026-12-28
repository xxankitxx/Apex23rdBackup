from fwd import *
sim.fsm=fsm2; b=base(); T=pd.concat([Q.early(),Q.t30()]); S=T[(T.book=='c20_9s')&(T.dte>0)]; X=T[(T.book=='c20_9x')&(T.dte>0)]
def ages(D):
    """c20_9x's pullback state on the rebuilt forward: [(second of the buy signal, side, age s)]"""
    f=fsm2(D); s=pd.Series(f); hi=s.shift(1).rolling(1200).max().values; lo=s.shift(1).rolling(1200).min().values; v=f-s.shift(1200).values; arm=None; out=[]
    for i in range(960+1202,21600):
        c=f[i]; sd=1 if c>hi[i] and v[i]>=40 else -1 if c<lo[i] and -v[i]>=40 else 0
        if sd:
            if arm is None or arm[0]!=sd: arm=[sd,f[i-1200],c,c,i]
            else: arm[2]=max(arm[2],c) if sd>0 else min(arm[2],c); arm[3]=arm[2]
            continue
        if arm is None: continue
        if i-arm[4]>900: arm=None; continue
        sd=arm[0]; e=arm[2]; arm[2]=max(e,c) if sd>0 else min(e,c); arm[3]=min(arm[3],c) if sd>0 else max(arm[3],c); imp=abs(arm[2]-arm[1]); ret=abs(arm[2]-arm[3])
        if imp<=0 or ret<.5*imp: continue
        if ret>.75*imp: arm=None; continue
        if (c-arm[3])*sd>=5: out.append((i,'CE' if sd>0 else 'PE',i-arm[4])); arm=None
    return out
rows=[]
for d,g in b[b.dte>0].groupby('day'):
    D=B.day(d); A=ages(D)
    for r in g.itertuples():
        s=D.sec(r.t_in); m=[(abs(i-s),a) for i,rr,a in A if rr==r.rr and s-25<=i<=s+10]; a=min(m)[1] if m else np.nan
        has=((S.day==d)&(S.rr==r.rr)&(S.strike==r.strike)&((S.t_in-r.t_in).abs()<=6)).any() if d in set(S.day)|set(X[X.day>='2026-11-04'].day) else None
        rows.append((d,hm(r.t_in),r.rr,r.strike,r.cost,a,has,r.t_in))
h=pd.DataFrame(rows,columns='day t rr k cost age in9s t_in'.split()); h.to_pickle('h.pkl'); print(h.drop(columns='t_in').to_string())
print('age rebuilt for %d of %d'%(h.age.notna().sum(),len(h))); print(pd.crosstab(h.age>660,h.in9s.astype(str)))
