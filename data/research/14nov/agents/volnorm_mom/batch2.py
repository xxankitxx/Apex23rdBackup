import sys; sys.path.insert(0,'.')
import numpy as np, pandas as pd, an, sim
pd.set_option('display.width',250)
A=an.load().sort_values(['day','i']).reset_index(drop=True)
def toward(L,th,c,cmax=99,nm='zR',m0=0,m1=400,typ=None):
    z=A[f'{nm}{L}']; s=np.sign(z); x=A.fo*s
    ok=(z.abs()>=th)&(x<=-c)&(x>=-cmax)&(A.minute>=m0)&(A.minute<m1)
    if typ: ok&=(A.typ==typ)
    return np.where(ok,s,0)
V={'tw_zR900_1.0_c25':toward(900,1.0,0.25),'tw_zR1200_0.75_c25':toward(1200,0.75,0.25),
   'tw_zR900_1.0_band20_60':toward(900,1.0,0.2,0.6),'tw_zI900_1.5_c25':toward(900,1.5,0.25,nm='zI'),
   'tw_zR600_1.0_c25':toward(600,1.0,0.25)}
out=[]; TT={}
for k,s in V.items():
    R,T=sim.run(A,s,k,note='batch2 momentum toward the day open (fo x dir <= -c)'); out.append(R); TT[k]=T
R=pd.concat(out); print(R[sim.COLS].to_string(index=False))
for k,T in TT.items():
    T.to_parquet(f'sim_{k}.parquet')
