"""Before any outcome: how large is the last-minute move at an UP break, how wide the quote, how many equal moments the same day offers."""
from hdr import *
t0=time.time(); X=[]; n=collections.Counter()
for d in strike_days()[::4]:
    w=Week(d); last={}; seen=set()
    for e in breaks(d):
        if e['dir']!='UP': continue
        k=e['key']; n['up']+=1
        if not w.has(k): n['next week']+=1; continue
        i=int(e['t'])-w.t0
        if e['label'].startswith('OR') and i<900: n['forming']+=1; continue
        if e['t']-last.get(k,-1e9)<180: n['close']+=1; continue
        last[k]=e['t']
        if i<61 or i+1+600>w.N-1-30: n['too early or late']+=1; continue
        b,a,m,age=w.q(k)
        if age[i]>3 or age[i+1]>3 or age[i-60]>3: n['no quote']+=1; continue
        x=100*(m[i]/m[i-60]-1); mv=np.full(w.N,np.nan); g=age<=3; mv[60:]=np.where(g[60:]&g[:-60],100*(m[60:]/m[:-60]-1),np.nan); mv[w.N-631:]=np.nan
        c=[int(np.sum(np.abs(mv-x)<=max(f*abs(x),lo))) for f,lo in ((.1,.1),(.15,.2),(.2,.25),(.25,.25))]
        X.append((x,100*(a[i+1]/b[i+1]-1),100*(a[i+1]/e['level']-1),a[i+1],100*(m[i]/m[max(0,i-300)]-1),i,*c))
        n['kept']+=1
X=np.array(X); print(dict(n),round(time.time()-t0,1),'s')
for j,nm in enumerate('last-minute move %|spread %|ask above line %|ask Rs|five-minute move %|second|equal seconds 10%|15%|20%|25%'.split('|')): print(nm,np.round(np.percentile(X[:,j],[1,5,25,50,75,95,99]),2))
print('share with move<=0',np.mean(X[:,0]<=0),'spread>5%',np.mean(X[:,1]>5),'fewer than 30 equal seconds',[round(float(np.mean(X[:,j]<30)),3) for j in (6,7,8,9)])
