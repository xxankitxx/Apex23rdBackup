import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import pickle,json,numpy as np
W=os.path.dirname(os.path.abspath(__file__))
def series(f):
    out={}
    for l in open(f'{W}/{f}.jsonl'):
        r=json.loads(l); out[r[0]]=r
    return out
def q(a): 
    a=np.asarray(a,float); return dict(n=len(a),median=round(float(np.median(a)),3),p90=round(float(np.percentile(a,90)),2),p99=round(float(np.percentile(a,99)),2),max=round(float(a.max()),2),ge1=round(100*float((a>=1).mean()),1),ge3=round(100*float((a>=3).mean()),2))
allrows=[]
for d,dd in (('2026-12-23','23'),('2026-12-24','24')):
    F=series(f'c_{dd}_FUT_1_base'); O=[series(f'c_{dd}_o{i}') for i in (1,2,3)]
    R=pickle.load(open(f'{W}/sr_{d}.pkl','rb'))
    secs=sorted(set().union(*[set(o) for o in O]))
    tot=np.array([ (F[t][1] if t in F else 0)+sum(o[t][1] for o in O if t in o) for t in secs]); cov=np.array([ (F[t][2] if t in F else 0)+sum(o[t][2] for o in O if t in o) for t in secs])
    fut=np.array([F[t][1] if t in F else 0 for t in secs]); opt=tot-fut
    print('\n===',d,'whole session rebuilt with the repair on: seconds',len(secs))
    print(' |points| whole row',q(abs(tot))); print(' |points| futures part',q(abs(fut))); print(' |points| option part',q(abs(opt)))
    print(' covered of 15: p10/50/90/99/max',np.percentile(cov,[10,50,90,99,100]).round(1))
    # against the record
    keep=[]
    for r in R:
        v=r[10]
        if r[7] or v is None: continue
        t=int(r[0]); side=1 if r[6]=='CE' else -1
        q4,val,pts=r[8][4]; pts=pts or 0; c4=15*(q4 or 0)
        fp=0.;fc=0.
        if v.get('fut') is not None:
            for a,s in (('sup',1),('res',-1)):
                if v.get(a+'_level') is not None: fp+=s*side*.045*v[a+'_depth']*v[a+'_strength']; fc+=4.5*v[a+'_depth']
        nf=F[t][1]*side if t in F else 0.; nc=F[t][2] if t in F else 0.
        ro=sum(o[t][1] for o in O if t in o)*side; rc=sum(o[t][2] for o in O if t in o)
        keep.append((r[3] is not None,pts,c4,fp,fc,pts-fp,c4-fc,nf,nc,ro,rc,r[9][0],r[9][1],r[9][2] is not None,bool(r[9][4]),bool(r[9][5]),t,side,v.get('premiums_tested') or 0,d=='2026-12-24'))
    K=np.array(keep,float); allrows.append(K)
    for name,m in (('held',K[:,0]==1),('flat (every 5th second)',K[:,0]==0)):
        k=K[m]; print(f' {name}: rows {len(k)}')
        print('   recorded (repair off)      ',q(abs(k[:,1])),'covered p50',np.median(k[:,2]).round(2))
        print('   recorded options + repaired futures',q(abs(k[:,5]+k[:,7])),'covered p50/90/max',np.percentile(k[:,6]+k[:,8],[50,90,100]).round(1))
        print('   fully rebuilt row          ',q(abs(k[:,9]+k[:,7])))
        print('   option part: recorded vs rebuilt, correlation',np.corrcoef(k[:,5],k[:,9])[0,1].round(3),'median gap',np.median(abs(k[:,5]-k[:,9])).round(3),'covered recorded/rebuilt p50',np.median(k[:,6]).round(2),np.median(k[:,10]).round(2))
np.save(f'{W}/joined.npy',np.concatenate(allrows))
K=np.concatenate(allrows); print('\n=== both days together')
for name,m in (('held',K[:,0]==1),('flat',K[:,0]==0),('all',K[:,0]>=0)):
    k=K[m]; print(name,'recorded',q(abs(k[:,1]))); print(name,'repaired',q(abs(k[:,5]+k[:,7])),'covered p10/50/90',np.percentile(k[:,6]+k[:,8],[10,50,90]).round(1))
