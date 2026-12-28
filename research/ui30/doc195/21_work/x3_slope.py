"""Slope of the volatility smile at the bought strike at each start (volatility per rupee of strike), from the out-of-the-money options one strike either side."""
import sys,time
sys.argv=[sys.argv[0],sys.argv[1]]
from x2_sample import *
P=pickle.load(open('state.pkl','rb'));f='slope.pkl';o=pickle.load(open(f,'rb')) if os.path.exists(f) else {};t0=time.time()
for d in P['days']:
    if d in o:continue
    if time.time()-t0>40:print('more');break
    K,Q,mid,exp,F,S,Fs,T,t=load(d,'engine' if d in P.get('lab_fwd',{}) else 'lab');A=P['R'][d];i=A[:,1].astype(int);k=A[:,3];v=[]
    for s in (-50,50):
        j=np.searchsorted(K,k+s);ok=(j<len(K))&(K[np.minimum(j,len(K)-1)]==k+s);j=np.minimum(j,len(K)-1);cs=K[j]>=Fs[i]
        v.append(np.where(ok,iv(np.where(cs,mid[i,j,0],mid[i,j,1]),Fs[i],K[j],T[i],cs),np.nan))
    o[d]=(v[1]-v[0])/100
else:print('ALL DONE')
pickle.dump(o,open(f,'wb'));print(len(o),round(time.time()-t0,1))
