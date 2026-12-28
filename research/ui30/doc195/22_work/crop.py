import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes, sys; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
from PIL import Image
# crop.py in.png out.png left top width height times
a=sys.argv; im=Image.open(a[1]).convert('RGB'); l,t,w,h=map(int,a[3:7]); k=int(a[7])
im.crop((l,t,l+w,t+h)).resize((w*k,h*k),Image.LANCZOS).save(a[2])
