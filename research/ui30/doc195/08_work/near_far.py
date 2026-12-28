# Two levels in one row: the one that scores (nearest level that HELD on that side) and the one shown as "Room" (nearest level of any kind).
# Recorded rows (repair off) and the rebuilt futures chart (repair on; base = session high/low, previous close, round numbers, swings; more = + OI peaks and today's AVWAP).
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,pickle,sys,numpy as np
W=sys.argv[1]; pc=lambda a,b: f'{a} of {b} ({100*a/max(b,1):.1f} %)'
tot=dict(n=0,cand=0,ahead=0,diff=0,behind_only=0,both=0,no=0); far=[]
for d in ('2026-12-23','2026-12-24'):
    for r in pickle.load(open(f'{W}/sr_{d}.pkl','rb')):
        v=r[10]
        if r[3] is None or r[7] or v is None or v.get('fut') is None: continue
        call=r[6]=='CE'; a,b=('res','sup') if call else ('sup','res')            # ahead of a call stands resistance, ahead of a put support
        tot['n']+=1; tot['cand']+=v['room_status']=='candidate'; tot['no']+=v['room_level'] is None
        A,B=v[a+'_level'],v[b+'_level']; tot['both']+=A is not None and B is not None
        if A is not None:
            tot['ahead']+=1
            if A!=v['room_level']: tot['diff']+=1; far.append(v[a+'_dist']-v['room_pts'])
        elif B is not None: tot['behind_only']+=1
n=tot['n']; print('RECORDED while held, futures price present:',n)
print('  next level ahead is an untested candidate',pc(tot['cand'],n)); print('  a held level ahead that scores',pc(tot['ahead'],n),'of these not the next level',pc(tot['diff'],tot['ahead']),'further by p50',np.median(far) if far else None)
print('  the only futures level that scores lies BEHIND the price, while the next one ahead earns nothing',pc(tot['behind_only'],n),'| both sides',tot['both'])
for v in ('base','more'):
    A=[]
    for dd in ('23','24'):
        for l in open(f'{W}/c_{dd}_FUT_1_{v}.jsonl'):
            t,ce,cov,tests,ev,ltp,sup,res,up,down,w,g=json.loads(l)
            for ahead,sc,be in ((up,res,sup),(down,sup,res)):
                A.append((dd=='24',ahead is not None,ahead is not None and ahead[2]>0,sc is not None,sc is not None and ahead is not None and ahead[4]!=sc[1],ahead[1] if ahead else np.nan,sc[7] if sc else np.nan,sc[5] if sc else np.nan,be is not None,(ahead[2]+ahead[3]) if ahead else np.nan))
    A=np.array(A,float)
    for nm,m in (('23 Dec',A[:,0]==0),('24 Dec',A[:,0]==1),('both',A[:,0]>=0)):
        a=A[m]; n=len(a); s=a[:,3]==1; d=a[:,4]==1; un=a[:,9]==0
        print(f'REBUILT {v} {nm}: second-and-side {n} | next level ahead: never tested {100*un.mean():.1f} %, tested {100*(~un).mean():.1f} % | a level that scores ahead {100*s.mean():.1f} %; it is not the next one in {100*d.sum()/s.sum():.1f} % of those, then {np.median(a[d,6]-a[d,5]):.1f} points further (p90 {np.percentile(a[d,6]-a[d,5],90):.0f}) | distance p50 next {np.nanmedian(a[:,5]):.1f}, scoring {np.nanmedian(a[:,6]):.1f} | strength of the far one p50 {np.median(a[d,7]):.0f}')
    b=(A[0::2,3]==1)&(A[1::2,3]==1); bad=(A[0::2,4]==1)|(A[1::2,4]==1)
    print(f'   both sides tested in {100*b.mean():.1f} % of seconds; in {100*(b&bad).sum()/b.sum():.1f} % of those the balance uses at least one level that is not the nearest on its side')
