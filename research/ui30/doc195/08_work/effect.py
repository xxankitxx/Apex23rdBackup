import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import pickle,json,numpy as np
from collections import Counter
W=os.path.dirname(os.path.abspath(__file__)); K=np.load(f'{W}/joined.npy')
R=[]
for d in ('2026-12-23','2026-12-24'):
    R+= [r for r in pickle.load(open(f'{W}/sr_{d}.pkl','rb')) if not r[7] and r[10] is not None]
assert len(R)==len(K)
queue=np.array([(r[8][2][0] or 0)>0 for r in R]); grade=np.array([r[9][3] for r in R])
held,pts,c4,net,cov,graded,ess,pend=K[:,0]==1,K[:,1],K[:,2],K[:,11],K[:,12],K[:,13]==1,K[:,14]==1,K[:,15]==1
npts=K[:,5]+K[:,7]; nc=K[:,6]+K[:,8]; cov2=np.minimum(100,cov-c4+nc); net2=net-pts+npts
day24=K[:,19]==1
def p(a): return np.percentile(a,[50,90,99,100]).round(2)
for name,m in (('held 23',held&~day24),('held 24',held&day24),('held both',held),('flat both',~held)):
    g1=ess&queue&(cov>=75-1e-9); g2=ess&queue&(cov2>=75-1e-9); n=m.sum()
    print(f'\n{name}: rows {n}; coverage p50 {np.median(cov[m]).round(1)} -> {np.median(cov2[m]).round(1)}; graded now {(g1&m).sum()} (recorded flag {(graded&m).sum()}) -> repaired {(g2&m).sum()}, newly graded {(g2&~g1&m).sum()}, lost {(g1&~g2&m).sum()}')
    # graded only thanks to this row's cover
    print('   graded rows that would fall under 75 without this row’s cover',(g1&(cov-c4<75-1e-9)&m).sum(),'-> repaired',(g2&(cov2-nc<75-1e-9)&m).sum())
    lo1,hi1=net-(100-cov),net+(100-cov); lo2,hi2=net2-(100-cov2),net2+(100-cov2)
    print('   uncertainty (missing points) p50',np.median(100-cov[m]).round(1),'->',np.median(100-cov2[m]).round(1),'| range past ±35 (one side certain):',((g1&((lo1>=35)|(hi1<=-35)))&m).sum(),'->',((g2&((lo2>=35)|(hi2<=-35)))&m).sum())
    print('   grade words recorded',Counter(grade[m]))
    # marginal effect on the net and on the reading the one total takes (net / coverage)
    ok=m&(cov>=25)
    ev=lambda a,b:np.clip(a/b,-1,1)
    a1=ev(net,cov); b1=ev(net-pts,np.maximum(cov-c4,1e-9)); a2=ev(net2,cov2); b2=ev(net2-npts,np.maximum(cov2-nc,1e-9))
    print('   what the row adds to the six-row balance |pts| p50/90/99/max',p(abs(pts[ok])),'->',p(abs(npts[ok])))
    print('   what the row does to the one total (evidence is 1 of 9 answers while held): |points of 100| p50/90/99/max',p(100*abs(a1-b1)[ok]/9),'->',p(100*abs(a2-b2)[ok]/9))
    big=ok&(abs(net-pts)>=10); away=np.sign(net-pts)*(a1-b1)<0; away2=np.sign(net2-npts)*(a2-b2)<0
    print('   when the other five rows lean by 10 or more: rows',big.sum(),'row pulls the reading toward zero in',round(100*away[big].mean(),1),'% ->',round(100*away2[big].mean(),1),'%; reading size p50',np.median(abs(a1[big])).round(3),'->',np.median(abs(a2[big])).round(3))
# flicker of the printed number while held, second to second, same trade
for d in (0,1):
    m=np.where(held&(day24==bool(d)))[0]; t=K[m,16]; P=pts[m]; V=np.array([R[i][8][4][1] if R[i][8][4][1] is not None else 0 for i in m],float); test=np.array([R[i][10].get('tests') or 0 for i in m]); tr=np.array([R[i][4] for i in m])
    c=(np.diff(t)<=1)&(np.diff(tr)==0); dp=np.abs(np.diff(np.round(P,2)))>1e-9; same=np.diff(test)==0
    s=np.sign(np.round(P,2)); flip=(s[1:]*s[:-1]<0)
    print('\nheld',('23','24')[d],'consecutive seconds',c.sum(),'two-decimal points changed',round(100*dp[c].mean(),1),'%; of those, with the same number of settled tests',round(100*(same&c&dp).sum()/(dp&c).sum(),1),'% ; sign flips per hour',round(3600*(flip&c).sum()/c.sum(),0),
      '| big number (reading) |value| p50/90/max',np.percentile(abs(V),[50,90,100]).round(1),'jump of 10 or more in one second',round(100*(abs(np.diff(V))[c]>=10).mean(),1),'%')
    r0=np.round(P); print('   whole-number print: zero in',round(100*(r0==0).mean(),1),'% ; changes in',round(100*(np.diff(r0)[c]!=0).mean(),2),'% of seconds')
