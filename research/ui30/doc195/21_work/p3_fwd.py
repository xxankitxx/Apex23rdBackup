"""When does the Lab's rule for the options' forward give up, and do the strikes agree with each other at those moments? 46 days, every 15 seconds."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import glob,sys,numpy as np
X=sys.argv[1];N=M=0;ag=[];agr=[];near=[];err=[];few=0;cn=[]
def rule(K,par,ref):                                                   # greeks.synthetic_forward, all moments at once
    dist=np.where(np.isfinite(par),np.abs(K[None]-ref[:,None]),np.inf);j=np.argsort(dist,1,kind='stable')[:,:2];v=np.take_along_axis(par,j,1).mean(1);return np.where(np.abs(v-ref)>150,ref,v)
for p in sorted(glob.glob(X+'/*.npz')):
    z=np.load(p);K=z['K'].astype(float);Q=z['Q'][::3].astype(float)/20;F=z['F'][::3].astype(float);S=z['S'][::3].astype(float);d=os.path.basename(p)[:10]
    b,a=Q[...,0],Q[...,1];mid=np.where((b>0)&(a>=b),(a+b)/2,np.nan);par=K+mid[...,0]-mid[...,1];c=np.isfinite(par).sum(1);u=np.isfinite(F)&(c>=2);par,F,S,c=par[u],F[u],S[u],c[u]
    v=np.sort(par,1);r=np.arange(len(v));sp=np.where(c>=5,v[r,np.maximum(c-2,0)]-v[r,1],np.nan);med=np.nanmedian(par,1)
    old=rule(K,par,F);ref=old==F;ok=np.isfinite(S);eng=rule(K,par,np.where(ok,S,med));own=rule(K,par,med);new=np.where(ref&(c>=5)&(sp<=30),own,old)
    N+=len(F);M+=ref.sum();ag.append(sp);cn.append(c);agr.append(sp[ref]);few+=int((c[ref]<5).sum());near.append((old-eng)[~ref&ok]);err.append(np.c_[new-eng,old-eng][ref&ok])
    if ref.any():print(d,'expiry',str(z['exp']),'| moments',len(F),'gave up at',int(ref.sum()),f'({100*ref.mean():.1f} %)','| future minus options forward, middle',round(float(np.median(F-med)),1),flush=True)
q=lambda x,p:np.round(np.nanpercentile(x,p),2);ag,agr,near,err,cn=map(np.concatenate,(ag,agr,near,err,cn))
print('all 46 days: moments',N,'gave up at',M,f'{100*M/N:.2f} %','| strikes with both prices: 1, 50 of 100',q(cn,[1,50]))
print('spread of the strikes (second highest minus second lowest) at all moments: 50, 90, 99, 99.9 of 100, most',q(ag,[50,90,99,99.9]),round(float(np.nanmax(ag)),1))
print('   at the moments it gave up: 50, 90, 99 of 100, most',q(agr,[50,90,99]),round(float(np.nanmax(agr)),1),'| over 30:',int(np.sum(agr>30)),'| fewer than five strikes:',few)
print('   distance from the engine forward there: new rule 50, 99 of 100, most',q(abs(err[:,0]),[50,99]),round(float(abs(err[:,0]).max()),2),'| old rule',q(abs(err[:,1]),[50,99]),round(float(abs(err[:,1]).max()),2))
print('ordinary moments, Lab rule minus engine rule: 1, 50, 99 of 100',q(near,[1,50,99]),'(the patch leaves these as they are)')
