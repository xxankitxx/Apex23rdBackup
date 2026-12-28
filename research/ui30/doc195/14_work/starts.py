"""Counts of rows with levels, and the spaced starts under two readings of 'non-overlapping 180-second start window'."""
import os; os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import glob, numpy as np, pandas as pd
H='D:/ApexOptions/research/ui30/doc195/14_work/'
d=pd.concat([pd.read_csv(f,dtype={'book':str}) for f in sorted(glob.glob(H+'levels/*.csv'))],ignore_index=True)
print('closes',len(d),'books',d.book.nunique(),'days with trades',d.day.nunique())
s=d[d.has_sr==1].copy(); print('rows with sr_in',len(s),'days',s.day.nunique(),'with at least one level',int(s.has_level.sum()))
print('missing px',int(s.px.isna().sum()),'missing key',int(s.key.isna().sum()),'missing t_in',int(s.t_in.isna().sum()))
s=s.sort_values(['day','t_in','book','row'],kind='stable')
def greedy(x,gap=180.0):
    last={};keep=[]
    for day,k,t in zip(x.day,x.key,x.t_in):
        q=(day,k); l=last.get(q)
        ok=l is None or t>=l+gap
        if ok: last[q]=t
        keep.append(ok)
    return np.array(keep)
g=greedy(s); print('greedy 180 s spacing',int(g.sum()))
s2=s[s.has_level==1]; print('greedy on rows with a level',int(greedy(s2).sum()))
for name,b in (('epoch bins',np.floor(s.t_in/180)),('bins from 09:15',np.floor((s.t_in-33300-19800*0)/180))):
    print(name,len(s.assign(b=b).drop_duplicates(['day','key','b'])))
# distinct start seconds
print('distinct day,key,t_in',len(s.drop_duplicates(['day','key','t_in'])))
s[g].to_csv(H+'starts.csv',index=False)
print(s[g].groupby('day').size().describe())
