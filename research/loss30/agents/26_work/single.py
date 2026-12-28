from lib import *; from scipy.stats import rankdata
# idea 7: every fact alone. within-day AUC for won / result rank correlation; choose on odd days, judge on even, and back
cols=[c for c in WIDE]; ds=np.arange(W0,len(DAYS)); R=np.full((len(cols),len(ds)),np.nan); V=R.copy()
yr=np.full(len(M),np.nan)
idx=[np.flatnonzero((di==d)&~re) for d in ds]; A=X[cols].values
for a,i in enumerate(idx):
    w=W[i]; y=rankdata(cost[i]); y=(y-np.average(y,weights=w))
    for c in range(len(cols)):
        x=A[i,c]; k=np.isfinite(x)
        if k.sum()<50 or np.ptp(x[k])==0: continue
        z=rankdata(x[k]); z=z-np.average(z,weights=w[k]); u=y[k]-np.average(y[k],weights=w[k]); R[c,a]=(w[k]*z*u).sum()/np.sqrt((w[k]*z*z).sum()*(w[k]*u*u).sum())
        h=x[k]>=np.quantile(x[k],.8); l=x[k]<=np.quantile(x[k],.2); cc=np.clip(cost[i][k],-20,40); V[c,a]=np.average(cc[h],weights=w[k][h])-np.average(cc[l],weights=w[k][l])
n=np.isfinite(R).sum(1); ok=n>=24; m=np.nanmean(R,1); se=np.nanstd(R,1)/np.sqrt(n); T=m/se
print('facts',ok.sum(),'|t|>2:',(abs(T[ok])>2).sum(),'expected by chance about',round(ok.sum()*.055),'|t|>3:',(abs(T[ok])>3).sum(),'expected',round(ok.sum()*.005))
o=np.argsort(-abs(np.where(ok,T,0)))[:15]
for c in o: print(cols[c],'corr',round(m[c],3),'t',round(T[c],1),'odd',round(np.nanmean(R[c,::2]),3),'even',round(np.nanmean(R[c,1::2]),3),'top fifth less bottom fifth',round(np.nanmean(V[c]),2))
for nm,a,b in (('choose odd judge even',0,1),('choose even judge odd',1,0)):
    ta=np.nanmean(R[:,a::2],1)/(np.nanstd(R[:,a::2],1)/4); ta[~ok]=0; p=np.argsort(-abs(ta))[:10]; sg=np.sign(ta[p])
    j=np.nanmean(R[p][:,b::2],1)*sg; v=np.nanmean(V[p][:,b::2],1)*sg; print(nm,'| ten best: same sign',int((j>0).sum()),'of 10, correlation there',round(np.nanmean(R[p][:,a::2]*sg[:,None]),3),'then',round(j.mean(),3),'| fifth against fifth',round(np.nanmean(V[p][:,a::2]*sg[:,None]),2),'then',round(v.mean(),2)); print('   ',[cols[c] for c in p])
al=np.nanmean(R[:,::2],1)[ok]; be=np.nanmean(R[:,1::2],1)[ok]; print('odd against even over all facts',round(np.corrcoef(al,be)[0,1],2))
# luck: signs of whole days flipped at random
r=np.random.default_rng(0); H=[]; G=[]
for _ in range(400):
    f=r.choice([-1,1],len(ds)); Q=R[ok]*f; t_=np.nanmean(Q,1)/(np.nanstd(Q,1)/np.sqrt(n[ok])); H.append((abs(t_)>2).sum()); G.append(abs(t_).max())
print('if no fact meant anything: |t|>2 count, middle and 95 %',np.percentile(H,[50,95]),'largest t',np.percentile(G,[50,95]).round(1),'found largest',round(abs(T[ok]).max(),1))
