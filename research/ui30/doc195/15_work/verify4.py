"""An independent plain re-calculation, from the raw quotes and the document's description only, of random visits of the whole-day set:
the level itself and the same distance on the other side. Compared with the tables. Usage: verify4.py <day index> <how many>"""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import sys,glob,numpy as np,random,statistics
R='D:/ApexOptions/research/'; H=R+'ui30/doc195/15_work/'; di=int(sys.argv[1]); days=[f.replace('\\','/').split('/')[-1][:-4] for f in sorted(glob.glob(R+'books25dec/px/2026*.npz'))]
P=np.load(R+f'books25dec/px/{days[di]}.npz',allow_pickle=False); keys=[str(k) for k in P['keys']]; a=P['a']; age=P['age']
z=np.load(H+f'out/v2_{di-di%3:02d}.npz',allow_pickle=False); M=z['meta']; X=z['X']; n=z['n']; K=[str(k) for k in z['keys']]
pick=[i for i in range(len(M)) if M[i,0]==di and M[i,9]==0 and n[i,5]>0]; random.seed(4); pick=random.sample(pick,min(int(sys.argv[2]),len(pick)))
def quote(q,t):
    if t<0 or t>=q.shape[0]: return None
    l,b,bq,o,oq=[round(float(v),2) for v in q[t]]
    if g[t]!=0 or not (b>0 and o>=b and bq>0 and oq>0 and o<=1.05*b): return None
    return b,o
def follow(q,sec,line,w,side):
    """walk forward second by second; returns reached, resolved, held, result after 5 and after 10 minutes"""
    last=0; contact=None; covered=False
    for k in range(1,91):
        x=quote(q,sec+k)
        if x is None: continue
        if k-last>5: break
        last=k
        if side*((x[0]+x[1])/2-line)<=w+1e-7: contact=sec+k; break
    if contact is None: return (1,0) if last==90 or (last>=85 and next((True for k in range(91,96) if quote(q,sec+k) and k-last<=5),False)) else (0,0)
    res=None; last=contact
    for t in range(contact,contact+91):
        x=quote(q,t)
        if x is None: continue
        if t-last>5: break
        last=t
        if side==1: back,thru=x[0]>=line+2*w-1e-9,x[1]<=line-2*w+1e-9
        else: back,thru=x[1]<=line-2*w+1e-9,x[0]>=line+2*w-1e-9
        if back or thru: res='held' if back else 'broke'; break
    out=[]
    ent=next((t for t in range(contact+1,contact+4) if quote(q,t)),None)
    for h in (300,600):
        e=next((quote(q,t) for t in range(contact+h,contact+h-4,-1) if quote(q,t)),None)
        if ent is None or e is None: out.append(None); continue
        b,o=quote(q,ent); r=100*(e[0]/o-1) if side==1 else 100*(1-e[1]/b); out.append(max(-30,min(30,r)))
    return (1,1,res,*out)
bad=0; cmp_=0; count={}
for i in pick:
    ki=keys.index(K[int(M[i,1])]); q=a[ki]; g=age[ki]; sec=int(M[i,4]); side=int(M[i,5]); w=float(M[i,10])
    past=[t for t in range(sec-60,sec) if quote(q,t)]; b,o=quote(q,past[-1]); mid=(b+o)/2; five=[]
    for t in past:
        e=[u for u in range(t-7,t-4) if u>=sec-60 and quote(q,u)]
        if e: five.append(abs(sum(quote(q,t))/2-sum(quote(q,e[-1]))/2))
    w2=max(.10,round(o-b,10),statistics.median(five)); assert abs(w2-w)<1e-6,(w,w2)
    lvl=float(M[i,12]); mir=round(round((2*mid-lvl)/.05)*.05,2)
    for line,sd,grp in ((lvl,side,0),(mir,-side,5)):
        f=follow(q,sec,line,w,sd); T=X[i,grp]; cmp_+=1; ok=(f[1]==int(T[1])) and (f[0]==int(T[0]) or len(f)==5)
        if ok and len(f)==5:
            ok&=(f[2] is not None)==bool(T[2]) and (f[2]=='held')==bool(T[3]); ok&=(f[3] is not None)==bool(T[4]) and (f[4] is not None)==bool(T[6])
            if f[3] is not None: ok&=abs(f[3]-T[5])<1e-3
            if f[4] is not None: ok&=abs(f[4]-T[7])<1e-3
        count[(grp,'untouched' if f[1]==0 else f[2])]=count.get((grp,'untouched' if f[1]==0 else f[2]),0)+1
        if not ok: bad+=1; print('differs',i,grp,f,T.round(4))
print(days[di],'visits',len(pick),'prices recomputed',cmp_,'different',bad,count)
