import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import pickle,numpy as np
W='D:/ApexOptions/research/ui30/doc195/20_work/'; S,_=pickle.load(open(W+'spot.pkl','rb'))
n=0
for d,(a,b) in sorted(S.items()):
    c=a[895:930]; j=np.diff(c); big=np.flatnonzero(np.abs(j)>12)
    if len(big): n+=1; print(d,[(int(x)-5+1,round(float(c[x]),1),round(float(c[x+1]),1)) for x in big])
print('days with a jump over 12 points inside 09:14:55 to 09:15:30:',n,'of',len(S))
