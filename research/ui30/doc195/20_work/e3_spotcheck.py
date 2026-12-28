import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import pickle,numpy as np,sqlite3,json
W='D:/ApexOptions/research/ui30/doc195/20_work/'
S,prev=pickle.load(open(W+'spot.pkl','rb')); T=pickle.load(open(W+'trades.pkl','rb'))
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True)
print('db spot last',con.execute("select max(ts) from bars where kind='spot' and interval='1minute'").fetchone())
for d in ('2026-10-21','2026-11-06','2026-11-23','2026-12-03','2026-12-08'):
    a,b=S[d]; c=a[900:900+22500]; ih,il=np.nanargmax(c),np.nanargmin(c); f=lambda i:'%02d:%02d:%02d'%((i+33300)//3600,(i+33300)//60%60,(i+33300)%60)
    j=np.abs(np.diff(c)); big=np.flatnonzero(j>25)
    print(d,'max',c[ih],f(ih),'min',c[il],f(il),'jumps over 25 points',len(big),[(f(int(x)),round(float(c[x]),1),round(float(c[x+1]),1)) for x in big[:8]])
    r=con.execute("select max(h),min(l) from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(d+' 09:15',d+' 15:30')).fetchone(); print('   database high, low',r)
e=[]
for r in T:
    if r['spot_in']:
        a,b=S[r['day']]; i=int(r['t_in'])-b; e.append((r['day'],abs(a[i]-r['spot_in']),abs(a[i-1]-r['spot_in'])))
v=np.array([min(x[1],x[2]) for x in e]); print('trades with a recorded index price',len(v),'archive differs by over 1 point',(v>1).sum(),'over 5',(v>5).sum()); from collections import Counter; print(Counter(x[0] for x in e if min(x[1],x[2])>5))
