import sys; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B, numpy as np
z=np.load('D:/ApexOptions/data/research/fastlab/2026-12-23.npz',allow_pickle=True); print({k:(z[k].shape,z[k].dtype) for k in z.files})
z=np.load('D:/ApexOptions/data/research/fastlab/2026-12-24.npz',allow_pickle=True); print(np.isfinite(z['fwd']).sum(), z['fwd'][:12])
D=B.day('2026-12-23'); print(len(D.keys),D.keys[:6]); 
for d in B.days():
    D=B.day(d); o=900; print(d,len(D.keys),'spot',[round(float(x),1) for x in D.spot[o-3:o+4]])
