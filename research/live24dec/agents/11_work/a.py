"""A1-A4, A6, A7 of PLAN.txt"""
import csv,sqlite3,collections,numpy as np,ctypes
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
R='D:/ApexOptions/research/'; rng=np.random.default_rng(11)
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True)
A=list(csv.DictReader(open(R+'live23dec/M/trades_hist2.csv')))
for r in A: r['net']=float(r['net_ret'])
C={}
def spot(d):
    if d not in C: C[d]={int(t[11:13])*60+int(t[14:16])-555:v for t,*v in con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(d+' 09:15',d+' 15:30'))}
    return C[d]
for r in A:
    if r['book']!='spot_orb45': continue
    sp=spot(r['day']); m=int(r['time_in'][:2])*60+int(r['time_in'][3:5])-556; s=1 if r['side']=='CE' else -1
    r['g']=None
    if m in sp and 0 in sp:
        o=sp[0][0]; hi=max(sp[k][1] for k in range(45) if k in sp); lo=min(sp[k][2] for k in range(45) if k in sp)
        r['g']=100*(sp[m][3]/o-1)*s; r['w']=100*(hi-lo)/o; r['m']=m+1; r['gw']=r['g']/r['w']; r['edge']=100*((hi if s>0 else lo)/o-1)*s; r['exp']=r['day']==r['expiry']; r['prem']=float(r['entry'])
O=lambda mode:[r for r in A if r['book']=='spot_orb45' and r['mode']==mode and r['g'] is not None]
P=O('path')
def boot(a,b,n=4000):
    D=sorted({r['day'] for r in a+b}); ix={d:i for i,d in enumerate(D)}; X=np.zeros((len(D),4))
    for q,j in((a,0),(b,2)):
        for r in q: X[ix[r['day']],j]+=r['net']; X[ix[r['day']],j+1]+=1
    z=X[rng.integers(0,len(D),(n,len(D)))].sum(1); w=z[:,0]/np.maximum(z[:,1],1)-z[:,2]/np.maximum(z[:,3],1); return np.percentile(w,[2.5,97.5])
M=lambda q:np.mean([r['net'] for r in q]) if q else float('nan'); L=lambda q:sum(r['net']<=0 for r in q)
def line(n,a,b):
    if len(a)<3 or len(b)<3: print(n,'far',len(a),'lost',L(a),'mean %+.2f'%M(a),'| near',len(b),'mean %+.2f'%M(b)); return
    lo,hi=boot(a,b); print(f"{n}: far {len(a)}, {L(a)} lost, {M(a):+.2f} | near {len(b)}, {L(b)} lost, {M(b):+.2f} | gap {M(a)-M(b):+.2f} ({lo:+.2f} to {hi:+.2f})")
sp5=lambda q,x=.5:([r for r in q if r['g']>=x],[r for r in q if r['g']<x])
if __name__=='__main__':
    print('A1 line'); T=np.round(np.arange(.2,.91,.05),2)
    for x in T: line('%.2f'%x,*sp5(P,x))
    q=sorted(P,key=lambda r:r['g']); print('equal tenths:')
    for i in range(10):
        z=q[i*len(q)//10:(i+1)*len(q)//10]; print('  %+.2f to %+.2f: %d, %d lost, %+.2f'%(z[0]['g'],z[-1]['g'],len(z),L(z),M(z)))
    print('A2')
    for n,f in [(h,lambda r,h=h:(r['day'][:4]+('H1' if r['day'][5:7]<'07' else 'H2'))==h) for h in('2024H2','2025H1','2025H2','2026H1','2026H2')]+[('calls',lambda r:r['side']=='CE'),('puts',lambda r:r['side']=='PE'),('expiry day',lambda r:r['exp']),('other day',lambda r:not r['exp'])]:
        line(n,*sp5([r for r in P if f(r)]))
    for m in('path','pess','opt'): line('fill '+m,*sp5(O(m)))
    print('A3'); a,b=sp5(P); a1=sorted(a,key=lambda r:r['net'])[5:]; b1=sorted(b,key=lambda r:-r['net'])[5:]
    line('far without 5 worst',a1,b); line('near without 5 best',a,b1); line('both',a1,b1)
    line('far without 5 worst, near without 5 worst too',a1,sorted(b,key=lambda r:r['net'])[5:])
    print('far net sorted',np.round(sorted(r['net'] for r in a),1)); print('exit reasons far',collections.Counter(r['reason'] for r in a),'near',collections.Counter(r['reason'] for r in b)); print('days in far',len({r['day'] for r in a}))
    print('A4'); w=np.quantile([r['w'] for r in P],[1/3,2/3])
    for i,n in enumerate(('narrow','middle','wide')): line(f'opening range {n} (cuts {w.round(2)})',*sp5([r for r in P if np.searchsorted(w,r['w'])==i]))
    for lo,hi,n in((0,46,'first minute 10:00'),(46,75,'10:01-10:30'),(75,165,'10:30-12:00'),(165,400,'from 12:00')): line(n,*sp5([r for r in P if lo<=r['m']<hi]))
    for n,k in (('range width',lambda r:r['w']),('range edge vs open',lambda r:r['edge']),('distance in range widths',lambda r:r['gw'])):
        v=[k(r) for r in P]; c=np.quantile(v,1-61/538); line(f'top 61 by {n} (>= {c:.2f})',[r for r in P if k(r)>=c],[r for r in P if k(r)<c])
    y=np.array([r['net'] for r in P]); days=sorted({r['day'] for r in P}); ix={d:[] for d in days}
    for i,r in enumerate(P): ix[r['day']].append(i)
    z=lambda v:(np.array(v,float)-np.mean(v))/np.std(v)
    for nm,f in (('0.5 line',[float(r['g']>=.5) for r in P]),('distance, per 0.1 %',[r['g']*10 for r in P])):
        X=np.c_[np.ones(len(P)),f,z([r['w'] for r in P]),z([r['m'] for r in P]),z([r['prem'] for r in P]),[float(r['exp']) for r in P],[float(r['side']=='CE') for r in P]]
        F=lambda i:np.linalg.lstsq(X[i],y[i],rcond=None)[0][1]; B=[F(np.concatenate([ix[days[k]] for k in rng.integers(0,len(days),len(days))]).astype(int)) for _ in range(1500)]
        print('regression,',nm,'after width, clock, premium, expiry, side: %+.2f (%+.2f to %+.2f)'%(F(np.arange(len(P))),*np.percentile(B,[2.5,97.5])))
    print('A6'); g=np.array([r['g'] for r in P])
    def tstat(g):
        o=[]
        for x in T:
            k=g>=x; n=k.sum(); o.append((y[k].mean()-y[~k].mean())/np.sqrt(y.var()*(1/n+1/(len(y)-n))))
        return np.array(o)
    t0=tstat(g); i5=list(T).index(.5); S=np.array([tstat(rng.permutation(g)) for _ in range(10000)])
    p5=(S[:,i5]<=t0[i5]).mean(); pb=(S.min(1)<=t0.min()).mean(); print('t by line',t0.round(2)); print('p at 0.5 one-sided %.4f, two-sided about %.4f, best of 15 lines %.4f, x20 checks: %.2f / %.2f'%(p5,2*p5,pb,min(1,40*p5),min(1,20*pb)))
    print('A7 pair, one position, two years')
    for mode in('path','pess','opt'):
        for skip in(False,True):
            by=collections.defaultdict(list)
            for r in A:
                if r['mode']==mode: by[r['day']].append(r)
            t=[];dr=[]
            for d,v in sorted(by.items()):
                v.sort(key=lambda r:(r['time_in'],r['book'])); free='';c=1.
                for r in v:
                    if r['time_in']<free or (skip and r['book']=='spot_orb45' and r['g'] is not None and r['g']>=.5): continue
                    free=r['time_out']; t.append(r['net']); c*=1+r['net']/100
                dr.append(100*(c-1))
            print(mode,'rule' if skip else 'as is','trades',len(t),'lost',sum(x<=0 for x in t),'mean %+.2f'%np.mean(t),'losing days',sum(x<0 for x in dr),'of',len(dr),'mean day %+.2f'%np.mean(dr))
