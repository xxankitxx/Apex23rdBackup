import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,pickle,numpy as np
W=os.path.dirname(os.path.abspath(__file__))
allr=[]
for dd in ('23','24'):
    for v in ('base','more'):
        R=[json.loads(l) for l in open(f'{W}/c_{dd}_FUT_1_{v}.jsonl')]
        res={'n':0,'ahead':0,'untested':0,'never held':0,'held':0,'scored':0,'differ':0}; near=[];far=[];st=[];words=[];lev=[];t=[];pt=[];extra=[]
        for r in R:
            ts,ce,cov,tests,ev,ltp,sup,rs,up,down,w,g=r
            for ahead,scored in ((up,rs),(down,sup)):           # a call looks up to resistance, a put looks down to support
                res['n']+=1
                if ahead:
                    res['ahead']+=1; near.append(ahead[1])
                    res['untested' if ahead[2]+ahead[3]==0 else 'never held' if ahead[2]==0 else 'held']+=1
                if scored:
                    res['scored']+=1; far.append(scored[7]); st.append(scored[5])
                    if ahead and ahead[4]!=scored[1]: res['differ']+=1; extra.append(scored[7]-ahead[1])
            t.append(ts); pt.append(ce); words.append(None if not up else (up[0],up[2],up[3])); lev.append(None if not up else up[0])
        n=res['n']; T=np.array(t); c=np.diff(T)==1; h=c.sum()/3600
        print(dd,v,'side-seconds',n,'| next level ahead: untested',round(100*res['untested']/n,1),'% tested but never held on that side',round(100*res['never held']/n,1),'% held before',round(100*res['held']/n,1),'% none',round(100*(n-res['ahead'])/n,1),'%')
        print('   a level that has held (the one that scores) exists ahead',round(100*res['scored']/n,1),'% of the time; when it does it is NOT the next level in',round(100*res['differ']/res['scored'],1),'%; distance next',np.median(near).round(1),'pts, scored',np.median(far).round(1),'pts (p90',np.percentile(far,90).round(0),'), further by',np.median(extra).round(1),'pts; strength of the scored p50',np.median(st))
        p2=np.array([f'{x:.2f}' for x in pt]); p0=np.array([round(x) for x in pt]); ch=lambda a:sum(1 for i in range(len(a)-1) if c[i] and a[i]!=a[i+1])/h
        print('   changes per hour while the price is read: two-decimal points',round(ch(p2)),'| whole points',round(ch(p0)),'| next level up (its price)',round(ch(lev)),'| next level and its record',round(ch(words)),'| sign of points',round(sum(1 for i in range(len(pt)-1) if c[i] and pt[i]*pt[i+1]<0)/h),'| whole points are 0 in',round(100*np.mean(p0==0),1),'% of seconds')
