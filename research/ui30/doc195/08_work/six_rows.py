# What the level row does to the six-row score, from the recorded rows of 23 and 24 Dec (held, not paused, with a breakdown) and the same seconds with the
# futures chart rebuilt with the repair on (its option half as recorded). Own arithmetic: cover = sum of budget x quality, net = sum of points, grade needs 75 covered.
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,pickle,sys,numpy as np
W=sys.argv[1]; B=[15,20,30,12,15,8]; rows=[]
for d in ('2026-12-23','2026-12-24'):
    F={r[0]:r for r in map(json.loads,open(f'{W}/c_{d[-2:]}_FUT_1_base.jsonl'))}
    for r in pickle.load(open(f'{W}/sr_{d}.pkl','rb')):
        v=r[10]
        if r[7] or v is None or r[3] is None: continue
        q=[x[0] or 0 for x in r[8]]; p=[x[2] or 0 for x in r[8]]; side=1 if r[6]=='CE' else -1
        fp=fc=0.                                                       # the futures half as it was recorded
        if v.get('fut') is not None:
            for a,s in (('sup',1),('res',-1)):
                if v[a+'_level'] is not None: fp+=s*side*15*.3*v[a+'_depth']*v[a+'_strength']/100; fc+=15*.3*v[a+'_depth']
        f=F.get(int(r[0])); cov=sum(b*x for b,x in zip(B,q)); net=sum(p); c4=15*q[4]
        rows.append((d[-1]=='4',net,cov,p[4],c4,p[4]-fp+(f[1]*side if f else 0),c4-fc+(f[2] if f else 0),r[9][0],r[9][1],r[9][2] is not None,bool(r[9][4]) and q[2]>0,int(r[0]),r[4]))
A=np.array(rows,float); day,net,cov,p4,c4,n4,m4,rn,rc,graded,ready=A[:,:11].T; graded=graded==1; ready=ready==1
print('rows',len(A),'| my net and cover against the recorded ones, largest gap',np.abs(net-rn).max().round(6),np.abs(np.minimum(cov,100)-rc).max().round(6))
pc=lambda m:f'{int(m.sum())} ({100*m.mean():.1f} %)'
q=lambda a:' / '.join(f'{x:.2f}' for x in np.percentile(a,[50,90,99,100]))
for nm,P,C in (('as recorded',p4,c4),('repair on',n4,m4)):
    N=net-p4+P; K=np.minimum(100,cov-c4+C); o=net-p4; k=cov-c4; g=ready&(K>=75-1e-9)
    print(f'\n{nm}: this row’s points p50/90/99/max {q(abs(P))} | covered p50/90/99/max {q(C)} | points per covered point p50 {np.median(abs(P[C>0])/C[C>0]):.3f}')
    print('   1 point or more',pc(abs(P)>=1),'| 3 or more',pc(abs(P)>=3),'| graded',pc(g),'| of them only thanks to this row’s cover',pc((k<75-1e-9)[g]))
    print('   the net changes its sign because of this row',pc((np.sign(np.round(N,9))*np.sign(np.round(o,9))<0)),'| largest net without it in those rows',np.abs(o[np.sign(np.round(N,9))*np.sign(np.round(o,9))<0]).max().round(2))
    e=np.clip(N/K,-1,1); e0=np.clip(o/np.maximum(k,1e-9),-1,1); ok=K>=25
    print('   net / cover, the figure the one total takes: size p50 without the row',np.median(abs(e0[ok])).round(4),'with it',np.median(abs(e[ok])).round(4),'| nearer zero with it in',pc((abs(e)<abs(e0))[ok]))
    print('   change of the one total (of 100) p50/90/99/max, all nine answering:',q(100*abs(e-e0)[ok]/9),'| only five answering:',q(100*abs(e-e0)[ok]/5))
    print('   net 35 or more after the missing points (needed for a grade other than Mixed)',int(((N-(100-K)>=35)|(N+(100-K)<=-35)).sum()))
