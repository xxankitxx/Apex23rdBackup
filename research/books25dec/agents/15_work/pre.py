import sys;sys.path.insert(0,'D:/ApexOptions/research/books25dec');import bench as B,numpy as np
for d in ('2026-11-03','2026-11-11','2026-11-19','2026-12-08','2026-12-18','2026-12-21','2026-12-24','2026-12-23'):
    s=B.day(d).spot; print(d,'pre-open',sorted({round(float(x),1) for x in s[600:899] if np.isfinite(x)})[-3:],[round(float(x),1) for x in s[897:912]])
# what the opening-range book would have bought with the right range
for d,t,rr in (('2026-12-01','10:23:41','PE'),('2026-12-10','12:50:12','PE'),('2026-12-09','10:42:44','PE'),('2026-12-01','10:01:57','PE'),('2026-12-10','10:43:22','PE')):
    X=B.day(d); i=int(t[:2])*3600+int(t[3:5])*60+int(t[6:])-32400+1
    sp=X.spot[i]; c=[]
    for k,j in X.ix.items():
        q=k.split('|')
        if len(q)==5 and q[4]==rr and np.isfinite(X.ask[j,i]) and X.ask[j,i]>20:
            c.append((abs(float(q[3])-sp-20*(1 if rr=='PE' else -1)),k))
    k=min(c)[1] if c else None
    if not k: print(d,t,'no contract'); continue
    j=X.ix[k]; e=X.ask[j,i]; b=X.bid[j,i:21600]; r=(b/e-1)*100; st=np.where(r<=-10)[0]; end=st[0] if len(st) else len(r)-1
    print(d,t,k,'buy',round(float(e),1),'best before stop %.1f'%np.nanmax(r[:end+1]),'stop -10 at',(i+int(end))//3600+9,((i+int(end))%3600)//60 if len(st) else 'never','15:00 %.1f'%r[-1],'spot',round(float(sp),1))
