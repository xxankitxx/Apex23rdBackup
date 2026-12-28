from lib import *
import pickle,time
E=pd.read_pickle(W+'e.pkl'); T=B.trades(); Y=T[(T.book=='c20_9y')&(T.dte==0)].copy(); rows=[]
hm=lambda t:time.strftime('%H:%M:%S',time.gmtime(t+19800))
for r in Y.itertuples():
    D=B.day(r.day); k=D.ix[B.key(r)]; i=D.sec(r.t_in); j=D.sec(r.t_out); a=D.ask[k]; w=a[i+1:i+121]; m=int(np.nanargmin(w)); e2=min(D.sec(r.t_in)+900,B.N-1); seg=D.bid[k,i:j+1]
    rows.append((r.day,hm(r.t_in),r.rr,int(r.strike),round(float(D.ltp[k,i-120]),2),r.entry,round(float(w[m]),2),m+1,round(float(np.nanmax(seg)),2),r.exit,hm(r.t_out),round(r.prem120,1),round(r.net,1),r.reason))
d=pd.DataFrame(rows,columns='day tin side k before2m buy low120 lows peak sold tout run net why'.split()); d['dip']=(d.low120/d.buy-1)*100
print(d[d.net<0].sort_values('run',ascending=False).head(12).to_string()); print(d.sort_values('net',ascending=False).head(10).to_string()); print(d[(d.net<0)].sort_values('dip').head(6).to_string())
for lo,hi in((0,15),(15,30),(30,999)): x=d[(d.run>=lo)&(d.run<hi)]; print(lo,hi,len(x),x.day.nunique(),'lost',(x.net<=0).sum(),'net',round(x.net.mean(),2),'sum',round(x.net.sum()))
n=T[(T.book=='c20_9y')&(T.dte>0)]; print('own record: expiry sum %.0f n %d; other sum %.0f n %d'%(Y.net.sum(),len(Y),n.net.sum(),len(n)), 'normal prem60 %.1f'%n.prem60.mean(), 'dip120 med %.1f'%n.dip120.median(), 'expiry-only share of all: overall prem60 %.1f'%T[T.book=='c20_9y'].prem60.mean())
VV,OUT,RN=pickle.load(open(W+'two.pkl','rb')); t=OUT[20]; last={}; od=[]
for x in t:
    key=(x[0],x[2]); m,n_=last.get(key,(-99,0)); n_=n_+1 if x[1]-m<15 else 1; last[key]=(x[1],n_); od.append(min(n_,4))
b=np.array([x[4][0] for x in t]); od=np.array(od); run=np.array([x[3] for x in t]); g=np.array([x[0] for x in t])
print('two-year repeat buys same side within 15 min:',[(k,int((od==k).sum()),round(b[od==k].mean(),2),round(100*(b[od==k]<=0).mean())) for k in(1,2,3,4)])
z=run>=30; print('refused >=30 two-year winners sum %.0f losers sum %.0f; of top 56 winners refused %d'%(b[z&(b>0)].sum(),b[z&(b<=0)].sum(),(z&(b>=np.quantile(b,.95))).sum()))
