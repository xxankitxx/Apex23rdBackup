# the plain +2 to +5 % sale on the Leader's normal-day pullbacks over two years (my fuller rebuild)
import sys; exec(open('two2.py').read().split("if __name__")[0])
P={}
for d in DAYS:
    z=np.load(f'{C}/{d}.npz')
    if str(z['exp'])==d: continue
    sp=ff(z['sp']); b=np.flatnonzero(np.isfinite(sp[:,3]))[0]; sp[:b]=sp[b,0]; cl=sp[:,3]; Z=dict(O={(int(k),str(r)):ff(a) for k,r,a in zip(z['k'],z['r'],z['o'])}); bz=0
    for m,s,a in leader(sp,'range'):
        M=m+1; o=opt(Z,round(cl[m]/50)*50-50*s,s)
        if M<bz or not ok(o,M): continue
        c,q=exS(o,cl,M,s,'ladder'); bz=q+1; P.setdefault('own',[]).append((d,c))
        for t in (2,3,5):
            x=None
            for r in range(M,q+1):                                   # stop counted before target inside a bar
                if o[r,2]<=.85*o[M,0]: break
                if o[r,1]>=o[M,0]*(1+(t+.51)/100): x=float(t); break
            P.setdefault(t,[]).append((d,c if x is None else x))
ds=sorted({d for d,_ in P['own']}); h=ds[len(ds)//2]
def day(v): 
    g={}; [g.__setitem__(d,g.get(d,1)*(1+c/100)) for d,c in v]; return np.array([100*(g[d]-1) for d in ds])
for k,v in P.items():
    c=np.array([x for _,x in v]); w=np.array([d<h for d,_ in v]); z=day(v)-day(P['own']); print(k,'n',len(c),'lost',(c<=0).sum(),'avg %.2f halves %.2f/%.2f'%(c.mean(),c[w].mean(),c[~w].mean()),'day gain %.2f'%z.mean())
