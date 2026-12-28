from lib import *
E=entries(); out=[]
for r in E.itertuples():
    D=B.day(r.day); k=D.ix[B.key(r)]; i=D.sec(r.t_in); ce=r.rr=='CE'; a=D.ask[k]; b=D.bid[k]
    o={}; o['i']=i; o['ask']=a[i]; o['std'],o['j']=net(D,k,i,a[i],ce,r.exp); sg=1 if ce else -1
    o['dayrun']=sg*(D.spot[i]-np.nanmin(sg*D.spot[max(900,i-1200):i+1])*sg) 
    h=min(i+(900 if r.exp else 5400),22000); m=b[i:h]; p=int(np.nanargmax(m)); o['best_h']=(m[p]/a[i]-1)*100
    o['dip_bp']=(np.nanmin(a[i:i+p+1])/a[i]-1)*100   # cheapest ask before that best
    for x in (3,5,8):
        q=np.nonzero(a[i+1:i+1801]<=a[i]*(1-x/100))[0]; o[f'w{x}']=q[0]+1 if len(q) else 9999
    out.append(o)
E=pd.concat([E,pd.DataFrame(out)],axis=1); E=E[E['std'].notna()]
ds={d:n for n,d in enumerate(sorted(E.day.unique()))}; E['odd']=E.day.map(ds)%2; E.to_pickle(W+'e.pkl'); M=E[E.main]
print('WIDE',len(E),'days',E.day.nunique(),'MAIN',len(M),M.day.nunique(),'expiry',M.exp.sum(),M[M.exp].day.nunique())
print('copy check: own real_net %.2f copy %.2f corr %.2f same sign %.0f%%'%(M.y_real_net.mean(),M['std'].mean(),M.y_real_net.corr(M['std']),100*((M.y_real_net>0)==(M['std']>0)).mean()))
def f(x): return f"n {len(x):4} days {x.day.nunique():3} lost {100*(x['std']<=0).mean():3.0f}% mean {x['std'].mean():+6.2f} sum {x['std'].sum():+7.0f} own {x.y_real_net.mean():+6.2f} med dip120 {x.dip120.median():+.1f}"
for n,X in (('WIDE',E),('MAIN',M)):
    for z in (True,False):
        Y=X[X.exp==z]; print('\n',n,'EXPIRY' if z else 'OTHER',f(Y),'| p60 %.1f p120 %.1f p300 %.1f nifty60 %.0f'%(Y.prem60.mean(),Y.prem120.mean(),Y.prem300.mean(),Y.nifty60.mean()))
        for lo,hi in ((-99,5),(5,10),(10,15),(15,20),(20,30),(30,50),(50,999)):
            y=Y[(Y.prem120>=lo)&(Y.prem120<hi)]
            if len(y): print(f'  run {lo:4} to {hi:4}',f(y))
print('\nBIG WINNERS and coming back (WIDE by std)')
for z in (True,False):
    Y=E[E.exp==z]; q=Y['std'].quantile(.9)
    for n,y in (('top tenth',Y[Y['std']>=q]),('other winners',Y[(Y['std']>0)&(Y['std']<q)]),('losers',Y[Y['std']<=0])):
        print('EXP' if z else 'OTH',n,len(y),'mean %.1f'%y['std'].mean(),' '.join(f"-{x}%in2min {100*(y[f'w{x}']<=120).mean():.0f}% in5 {100*(y[f'w{x}']<=300).mean():.0f}%" for x in(3,5,8)),'cheapest before best, median %.1f'%y.dip_bp.median())
print(M.sort_values('std',ascending=False).head(15)[['day','rr','strike','time' if 'time' in M else 't_in','ask','prem120','std','y_real_net','w3','w5','w8','dip_bp','best_h']].to_string())
print(M.sort_values('y_real_net').head(3).to_string() if 0 else '')
