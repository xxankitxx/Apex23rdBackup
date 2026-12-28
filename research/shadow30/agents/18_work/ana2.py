import sys; src=open('ana.py').read().split("print('leader old move")[0]; exec(src)
for w in ('close','range'):
    for k in ('simple','ladder'):
        a,b=R[f'L {w} {k} fresh'],R[f'L {w} {k} old']; z=dy(a)-dy(a+b); print(w,k,rd(a,b),'| day gain %+.2f halves %+.2f/%+.2f'%(z.mean(),z[:len(z)//2].mean(),z[len(z)//2:].mean()))
a,b=R['CH rent 1.5+'],R['CH rent 1-1.5']; z=dy(a)-dy(a+b); print('channel rent',rd(a,b),'day gain %+.2f'%z.mean())
for n in ('itm0','itm50','random side'): print('B12',n,st(R[f'B12 {n} normal']+R[f'B12 {n} expiry']))
