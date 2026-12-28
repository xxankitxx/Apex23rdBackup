import numpy as np,datetime,csv
Z=np.load('today.npz'); L,H,B,A=Z['L'],Z['H'],Z['B'],Z['A']
def ff(a):
    ok=np.isfinite(a); ix=np.where(ok,np.arange(len(a)),0); np.maximum.accumulate(ix,out=ix); return a[ix]
hm=lambda s:str(datetime.timedelta(seconds=int(s)+33300))
for r in list(csv.DictReader(open('live.csv')))[-3:]:
    c={'25500|PE':3,'25400|PE':4,'25350|CE':5}[r['key'][-8:]]; i=int(float(r['t_in']))-1798083900; o=int(float(r['t_out']))-1798083900; e=float(r['entry']); p=ff(L[:,c]); sp=ff(L[:,0]); bn=ff(L[:,2]); b=ff(B[:,c]); d=1 if r['side']=='CE' else -1
    print('\n',r['time_in'],r['key'][-8:],'entry',e,'exit',r['exit'],r['ret'],r['reason'],'| spread',round(ff(A[:,c])[i]-b[i],2))
    print(' premium at -20,-15,-10,-5,-3,-2,-1 min, 0:',[round(float(p[i-60*m]),1) for m in(20,15,10,5,3,2,1,0) if i-60*m>=0],'| 10-min mean of minute closes',round(float(np.mean([p[(i//60-q)*60+59] for q in range(1,11) if (i//60-q)>=0])),1),'| low/high of last 10 min',np.nanmin(L[max(0,i-600):i,c]),np.nanmax(H[max(0,i-600):i,c]))
    print(' Nifty at the same times, with the trade +:',[round(float((sp[i-60*m]-sp[i])*d),1) for m in(20,15,10,5,3,2,1) if i-60*m>=0],' Bank Nifty 5 min before, with trade +:',round(float((bn[i]-bn[i-300])*d),1))
    seg=H[i+1:o+1,c]; k=int(np.nanargmax(seg)); lo=L[i+1:o+1,c]; kl=int(np.nanargmin(lo))
    print(' while held: best last price',np.nanmax(seg),f'{100*(np.nanmax(seg)/e-1):+.1f} % at',hm(i+1+k),'| worst',np.nanmin(lo),f'{100*(np.nanmin(lo)/e-1):+.1f} % at',hm(i+1+kl),'| best bid %+.1f'%(100*(np.nanmax(b[i+1:o+1])/e-1)))
    print(' after minutes 1,2,3,5,10,15,20,25 %:',[round(float(100*(p[i+60*m]/e-1)),1) for m in(1,2,3,5,10,15,20,25) if i+60*m<=o],'| Nifty best with trade %+.1f, worst %+.1f, at sale %+.1f'%(np.nanmax((sp[i:o]-sp[i])*d),np.nanmin((sp[i:o]-sp[i])*d),(sp[o]-sp[i])*d))
    af=L[o:min(o+1800,11900),c]; print(' in the next 30 min (to 12:33): high %+.1f low %+.1f %% against entry'%(100*(np.nanmax(af)/e-1),100*(np.nanmin(af)/e-1)))
