from lib import *; import pickle,glob
won=(cost>0)*1.; ns=(M.how!='STRAIGHT').values*1.; big=(cost>=10)*1.; same=M.same.values
def rep(s,y,k=None): v=np.array(list(aucs(s,y).values())); return rng(v),f'{(v>.5).sum()}/{len(v)} days, {v.min():.2f} to {v.max():.2f}'
for f in sorted(glob.glob('s_*.pkl')):
    s,q=pickle.load(open(f,'rb')); m=money(s); u=money(s,same); print(f[2:-4],'| won',*rep(s,won),'| not straight',*rep(s,ns),'| big win',*rep(s,big),'| same exit won',*rep(s,np.where(np.isfinite(same),same>0,np.nan).astype(float)),'| top tenth',round(m[:,0].mean(),2),'less all',rng(m[:,0]-m[:,1]),'same exit',rng(u[:,0]-u[:,1]),'odd/even',(m[:,0]-m[:,1])[::2].mean().round(2),(m[:,0]-m[:,1])[1::2].mean().round(2))
