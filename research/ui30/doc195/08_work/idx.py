import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import numpy as np,glob,json
W=os.path.dirname(os.path.abspath(__file__)); days=[];out=[];base=[]
for f in sorted(glob.glob('D:/ApexOptions/research/books25dec/px/*.npz')):
    z=np.load(f,allow_pickle=True); keys=[str(k) for k in z['keys']]; i=keys.index('NIFTY|SPOT')
    p=z['a'][i,900:23400,0].astype('<f4').copy(); p[z['age'][i,900:23400]>5]=0; out.append(p); days.append(f[-14:-4]); base.append(int(z['base'])+900)
np.stack(out).tofile(f'{W}/idx.f32'); json.dump({'days':days,'base':base,'n':22500},open(f'{W}/idx.json','w')); print(len(days),out[0].shape)
