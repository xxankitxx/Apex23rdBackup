"""Sums of g1_line.py: how often is the price still beyond the line after 60 / 180 s, beside the same option from the same distance at an equal moment of that day."""
from hdr import *
X=np.concatenate([np.load(p) for p in sorted(glob.glob(W+'line_*.npy'))]); di=X[:,0].astype(int); r=np.random.default_rng(4); E=np.unique(di[X[:,1]>0]); N=np.setdiff1d(np.arange(40),E); w=np.zeros((10000,40),np.float32)
for part in (E,N):
    k=part[r.integers(0,len(part),(10000,len(part)))]
    for j in range(len(part)): np.add.at(w,(np.arange(10000),k[:,j]),1)
def ci(m,v):
    S=np.bincount(di[m],v[m].astype(float),40); n=np.bincount(di[m],minlength=40).astype(float); b=(w@S)/(w@n); return '%.1f (%.1f to %.1f)'%(S.sum()/n.sum(),*np.percentile(b,[2.5,97.5]))
print(len(X),'breaks; distance of the middle beyond the line, middle value %.2f %%'%np.median(X[:,5]))
for nm,m in (('all',X[:,0]>=0),('up',X[:,3]>0),('down',X[:,3]<0),("document's own rows",X[:,4]>0),('ordinary',X[:,1]==0),('expiry',X[:,1]>0)):
    for c,t in ((7,60),(13,180)):
        print(nm.ljust(20),t,'s n',int(m.sum()),'| still beyond the line %',ci(m,100*X[:,c]),'equal moment, same distance',ci(m,100*X[:,c+1]),'difference',ci(m,100*(X[:,c]-X[:,c+1])),'| further than at the break %',ci(m,100*X[:,c+2]),'equal moment',ci(m,100*X[:,c+3]),'| middle change',round(float(np.median(X[m,c+4])),3),'equal moment',round(float(np.median(X[m,c+5])),3))
