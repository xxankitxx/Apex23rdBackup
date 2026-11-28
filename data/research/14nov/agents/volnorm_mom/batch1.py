import sys; sys.path.insert(0,'.')
import numpy as np, pandas as pd, an, sim
pd.set_option('display.width',250)
A=an.load().sort_values(['day','i']).reset_index(drop=True)
def agree(th, Ls=(300,900,1800)):
    zz=np.vstack([A[f'zI{L}'] for L in Ls]); return np.where((zz>=th).all(0),1,np.where((zz<=-th).all(0),-1,0))
def zs(col,th,m0=0,m1=400):
    z=A[col]; ok=(A.minute>=m0)&(A.minute<m1)
    return np.where(ok&(z>=th),1,np.where(ok&(z<=-th),-1,0))
V={'agree1.0':agree(1.0),'agree1.5':agree(1.5),'zI900_2.5':zs('zI900',2.5),'zR900_1.5':zs('zR900',1.5),
   'aft_zI1800_1.5':zs('zI1800',1.5,240,300),'zI600_2.5':zs('zI600',2.5)}
out=[]
for k,s in V.items():
    R,T=sim.run(A,s,k,note='batch1 momentum level signals')
    out.append(R)
R=pd.concat(out); print(R[sim.COLS].to_string(index=False))
