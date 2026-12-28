# is my minute-bar method harsher than the seconds? same live buys of spot_ft_prem10, both ways, all 46 days
from lib import *
src=open('live2.py').read(); exec(src[src.index('def walk'):src.index("print('##### 4")].split("END=")[0]); END=22440
T=pd.read_pickle('T.pkl'); z=T[T.book=='spot_ft_prem10']; out=[]
for r in z.itertuples():
    D=B.day(r.day); k=D.ix[r.key]; M=(r.i-900)//60+1
    if M>340: continue
    L=pd.Series(D.ltp[k]).ffill().values[900:900+22500].reshape(375,60); o=np.stack([L[:,0],np.nanmax(L,1),np.nanmin(L,1),L[:,-1]],1); rec=[r.day]
    for up,dn in ((40,20),(10,10)):
        c,_=walk(r.day,r.key,r.i,END,br(up,dn)); c2,_=walk(r.day,r.key,900+M*60,END,br(up,dn)); en=o[M,0]; x=None
        for q in range(M,359):
            if o[q,2]<=en*(1-dn/100): x=min(en*(1-dn/100),o[q,0])/en-1; break
            if o[q,1]>=en*(1+up/100): x=max(en*(1+up/100),o[q,0])/en-1; break
        rec+=[c,c2,100*(x if x is not None else o[359,0]/en-1)-.51]
    out.append(rec)
q=pd.DataFrame(out,columns='day s40 s40_nextmin m40 s10 s10_nextmin m10'.split()); print(len(q)); print(q.groupby(q.day.isin(L30)).mean(numeric_only=True).round(2)); print(q.mean(numeric_only=True).round(2))
