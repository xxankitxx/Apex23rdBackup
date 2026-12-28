"""Does a red-just-after-buying line add anything to the number already on the page? Paper record (40 sessions) and the 471 earlier sessions.
Fixed before looking: squared error and ranking; the paper cells are scored leaving their own day out; ranges from whole days drawn."""
from page import *
import csv
def auc(s,y):
    s=np.array(s,float);y=np.array(y)>0; o=np.argsort(np.argsort(s,kind='stable'),kind='stable').astype(float)
    u,inv=np.unique(s,return_inverse=True); rk=np.zeros(len(u));cnt=np.bincount(inv); c=np.cumsum(cnt); rk=(c-cnt+1+c)/2; r=rk[inv]
    n1=y.sum();n0=(~y).sum(); return (r[y].sum()-n1*(n1+1)/2)/(n1*n0)
bookrate={b:100*own['books'][b]['won']/own['books'][b]['n'] for b in own['books']}
# paper record
P=[]
for r in rows:
    t=r['t']; h=r['h']; k=np.where(t.t<=h)[0]; g=100*(t.b[k[-1]]/(fl(t.m['entry_ask']) or t.paid)-1)
    p=round(100*SO.predict(tbl['weights'],t.book,max(h,60),g,t.m['expiry']==t.day),1)
    P.append(dict(day=t.day,book=t.book,h=h,v=r['v'],c=r['c'],y=r['y'],p=p,band=own['bands'][min(4,int(p/20))]['happened'],base=bookrate[t.book]))
Y=[]
for r in csv.DictReader(open('hist_marks.csv')):
    for h in(30,60,120):
        if r[f'v{h}']=='': continue
        v=float(r[f'v{h}']); p=round(100*SO.predict(tbl['weights'],r['book'],max(h,60),v+.30,bool(int(r['zero']))),1)
        Y.append(dict(day=r['day'],book=r['book'],h=h,v=v,c=cell(v),y=100.*(float(r['net'])>0),p=p,band=own['bands'][min(4,int(p/20))]['happened'],base=bookrate[r['book']]))
def cellrate(x,h,skip=None):
    out={}
    for c in('0-2','2-5','>5','not red'):
        z=[q['y'] for q in x if q['h']==h and q['c']==c and q['day']!=skip]; out[c]=np.mean(z) if z else np.nan
    return out
for h in(30,60,120):
    z=[q for q in P if q['h']==h]; cr={d:cellrate(P,h,d) for d in {q['day'] for q in z}}
    for q in z: q['cell']=cr[q['day']][q['c']]
    full=cellrate(P,h); w=[q for q in Y if q['h']==h]
    for q in w: q['cell']=full[q['c']]
    for nm,s in(('paper 40 sessions',z),('471 earlier sessions',w)):
        e={k:np.mean([(q['y']-q[k])**2 for q in s])/100 for k in('base','band','cell')}; a={k:auc([q[k] for q in s],[q['y'] for q in s]) for k in('base','band','p','v','cell')}
        d=rng_([(q['day'],((q['y']-q['band'])**2-(q['y']-q['cell'])**2)/100) for q in s]); d0=rng_([(q['day'],((q['y']-q['base'])**2-(q['y']-q['band'])**2)/100) for q in s])
        print(f"{h:3d}s {nm:21s} n {len(s):4d} squared error: book share {e['base']:.2f} page band {e['band']:.2f} red-depth line {e['cell']:.2f} | line better than band by {e['band']-e['cell']:+.2f} ({d[0]:+.2f} to {d[1]:+.2f}) | band better than book share by {e['base']-e['band']:+.2f} ({d0[0]:+.2f} to {d0[1]:+.2f}) | ranking: book {a['base']:.3f} band {a['band']:.3f} depth line {a['cell']:.3f} model {a['p']:.3f} gain alone {a['v']:.3f}")
# red minus not red, day ranges
def dif(s):
    k=sorted({q['day'] for q in s}); ix={d:i for i,d in enumerate(k)}; S_=np.zeros((2,len(k)));N=np.zeros((2,len(k)))
    for q in s: g=int(q['v']<0); S_[g,ix[q['day']]]+=q['y']; N[g,ix[q['day']]]+=1
    r=np.random.default_rng(2).integers(0,len(k),(10000,len(k))); m=[S_[g][r].sum(1)/np.maximum(N[g][r].sum(1),1) for g in(0,1)]; return S_[1].sum()/N[1].sum()-S_[0].sum()/N[0].sum(),np.percentile(m[1]-m[0],[2.5,97.5])
for h in(30,60,120):
    for nm,s in(('paper',P),('earlier',Y)): a,b=dif([q for q in s if q['h']==h]); print(h,nm,'won, red minus not red: %.1f points (%.1f to %.1f)'%(a,*b))
