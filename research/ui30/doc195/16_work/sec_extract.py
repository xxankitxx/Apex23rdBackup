# NIFTY, one price a second, 46 recorded days: a small extract. sec_extract.py <first> <last> <out>
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import numpy as np,glob,sys,time
t=time.time(); f=sorted(glob.glob("D:/ApexOptions/research/books25dec/px/2*.npz"))[int(sys.argv[1]):int(sys.argv[2])]; X=[];A=[];D=[]
for p in f:
    z=np.load(p,allow_pickle=False); k=[str(q) for q in z["keys"]].index("NIFTY|SPOT"); X.append(z["a"][k,:,0].copy()); A.append(np.minimum(z["age"][k],9999).astype("f4")); D.append(p[-14:-4])
np.savez_compressed(sys.argv[3],px=np.stack(X),age=np.stack(A),days=np.array(D)); print(len(D),D[0],D[-1],round(time.time()-t,1),"s")
