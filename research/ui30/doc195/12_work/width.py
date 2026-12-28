# How wide is the new line on the card? The page's second font (Segoe UI) at the card's own size, against the inside of the middle small card.
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
from PIL import ImageFont
import glob,numpy as np
F={px:ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',px*10) for px in (13,15)}
L=[l for f in sorted(glob.glob('lines_*.txt')) for l in open(f,encoding='utf8').read().split('\n') if l]
W={px:np.array([F[px].getlength(l)/10 for l in L]) for px in F}
print('lines',len(L),'files',len(glob.glob('lines_*.txt')),'letters: usual %d, 95 of 100 below %d, longest %d'%(np.median([len(l) for l in L]),np.percentile([len(l) for l in L],95),max(len(l) for l in L)))
print('longest line:',max(L,key=lambda l:F[13].getlength(l)))
for screen in (1280,1366,1440,1536,1920):
    content=min(1880,screen-15)-36; inner=(content-20)/3.25-28-2; px=15 if screen-15>=1700 else 13; w=W[px]
    print('screen %d: room %.0f, usual line %.0f, longest %.0f pixels, cut off in %.1f of 100 updates; with a 10 %% wider font %.1f'%(screen,inner,np.median(w),w.max(),100*(w>inner).mean(),100*(1.1*w>inner).mean()))
