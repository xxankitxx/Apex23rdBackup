import sys; sys.path.insert(0,'.')
import numpy as np, pandas as pd, an, sim
pd.set_option('display.width',250)
A=an.load().sort_values(['day','i']).reset_index(drop=True)
E=A[A.typ=='expiry'].reset_index(drop=True)
out=[]
for L in (600,900,1200):
    for th in (1.25,1.5,1.75):
        if (L,th)==(900,1.5): continue        # already scored in batch1 (zR900_1.5)
        z=E[f'zR{L}']; s=np.where(z>=th,1,np.where(z<=-th,-1,0))
        R,T=sim.run(E,s,f'exp_zR{L}_{th}',note='batch3 expiry-day realised-vol-normalised momentum grid',types=('expiry',)); out.append(R)
R=pd.concat(out); print(R[sim.COLS].to_string(index=False))
