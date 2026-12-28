import sys; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B, numpy as np, pandas as pd
T=B.trades(); T=T[T.book=='spot_orb45']
hm=lambda i:f"{9+i//3600:02d}:{i%3600//60:02d}:{i%60:02d}"
print(len(B.days()),B.days()[0],B.days()[-1])
for d in B.days():
    X=B.day(d); s=X.spot; r=s[900:3600]; r=r[np.isfinite(r)&(r>0)]
    if len(r)<1000: print(d,'few spot',len(r)); continue
    hi,lo=r.max(),r.min(); w=s[3600:20700]; u=np.where(w>hi)[0]; n=np.where(w<lo)[0]
    exp=[(x,hm(3600+int(a[0]))) for x,a in(('CE',u),('PE',n)) if len(a)]
    got=[(a.rr,hm(int(a.t_in-X.base))) for a in T[T.day==d].itertuples()]
    g=set(a for a,_ in got); 
    print(d,'OR',round(float(lo),1),round(float(hi),1),'expected',exp,'got',got,'' if g==set(a for a,_ in exp) else '<<< DIFF')
