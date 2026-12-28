# headline figures, own code, only counts and the account
import sys,pickle,numpy as np,pandas as pd,calendar,time
F=pd.read_pickle('D:/ApexOptions/research/loss30/facts.pkl'); f=F[F.period=='last30'].copy(); D=sorted(f.day.unique()); E=sorted(F[F.period=='early16'].day.unique()); print(len(D),len(E))
acc=f.book.str.startswith(('conductor','trial_')); K=['day','rr','strike']
f['a']=f.t_in.round(); f['z']=f.t_out.round(); lost=f.cost<=0
for nm,g in (('all books+accounts',f),('no accounts',f[~acc])):
    u=g.drop_duplicates(K+['a','z']); l=u.cost<=0
    print(nm,len(u),'lost',l.sum(),'straight',(l&(u.peak_bid<1)).sum(),'1-5',(l&u.peak_bid.between(1,5,inclusive='left')).sum(),'5-10',(l&u.peak_bid.between(5,10,inclusive='left')).sum(),'10+',(l&(u.peak_bid>=10)).sum(),'buys',g.drop_duplicates(K+['a']).shape[0], 'tradeid',g.trade.nunique())
    for t,m in (('prem60>=5',u.prem60>=5),('slip>=.35',u.slip_pct>=.35),('spread>=.26',u.spread_pct>=.26),('dear',u.dear),('fair',~u.dear)):
        x=u[m]; print('  ',t,len(x),(x.cost<=0).sum(),round(x.cost.mean(),2))
for b in ('apex_edge','spot_orb45','random_entry','c20_9y'):
    x=f[f.book==b]; l=x.cost<=0; print(b,len(x),l.sum(),'straight',(l&(x.peak_bid<1)).sum(),'5+',(x.peak_bid>=5).sum(),'5+lost',(l&(x.peak_bid>=5)).sum(),'dear',x.dear.sum(),(l&x.dear).sum(),round(x[x.dear].cost.mean(),2),round(x[~x.dear].cost.mean(),2))
# 18's dearest tenth, books only
u=f[~acc].drop_duplicates(K+['a','z']); u['exp']=u.expiry==u.day
for col in ('vs_avg10','prem60','slip_pct','spread_pct','iv_rise'):
    for e in (False,True):
        x=u[(u.exp==e)&u[col].notna()]; q=x[x[col]>=x[col].quantile(.9)]; print(col,'expiry' if e else 'ordinary',len(q),'won',(q.cost>0).sum(),round(q.cost.mean(),2),'/',round(x.cost.mean(),2),'cut',round(x[col].quantile(.9),2), 'fixed cut',((x[col]>=(35 if e else 10)).sum() if col=='vs_avg10' else ''))
# account: own walk
def base(d): return calendar.timegm(time.strptime(d,'%Y-%m-%d'))-19800+9*3600
G={}
for r in F[F.book.isin(['apex_edge','spot_orb45','sq_expand','rev_fbreak','c20_9y'])].itertuples(): G.setdefault((r.book,r.day),[]).append((int(r.t_in-base(r.day)),int(r.t_out-base(r.day)),r.cost))
for r in pickle.load(open('D:/ApexOptions/research/loss30/orb_right.pkl','rb')): G.setdefault(('orb_right',r['day']),[]).append((r['a'],r['z'],r['cost']))
def walk(P,days):
    T=[];day=[];tr=[]
    bl=[]
    for d in days:
        free=-1;m=1.;n=0
        for a,i,z,c in sorted((a,i,z,c) for i,b in enumerate(P) for a,z,c in G.get((b,d),[])):
            if a<free: bl.append(c); continue
            free=z;m*=1+c/100;T.append(c);n+=1
        day.append((m-1)*100); tr.append(n)
    day=np.array(day);T=np.array(T);tr=np.array(tr); s=np.sort(day)
    print('>'.join(P),'lost',(T<=0).sum(),'of',len(T),'avg',round(T.mean(),2),'losing days',((day<=0)&(tr>0)).sum(),'of traded',(tr>0).sum(),'avg day',round(day.mean(),2),'worst',round(day.min(),1),'fresh lakh',round(day.sum()/100,2),'grow',round(np.prod(1+day/100),2),'no best3 fresh',round(s[:-3].sum()/100,2),'grow',round(np.prod(1+s[:-3]/100),2),'nobest3 avg',round(s[:-3].mean(),1),'halves',round(day[:15].mean(),1),round(day[15:].mean(),1),'grow halves',round(np.prod(1+day[:15]/100),2),round(np.prod(1+day[15:]/100),2),'blocked',len(bl),np.round(bl[:8],1)); return day
P=['apex_edge','orb_right']
for d,t in ((D,'30'),(E,'16')):
    print('==',t)
    for Q in (P,['apex_edge'],['orb_right'],['c20_9y'],['apex_edge','spot_orb45'],['apex_edge','sq_expand'],['apex_edge','orb_right','rev_fbreak'],['apex_edge','orb_right','sq_expand','rev_fbreak']): walk(Q,d)
a,b=walk(['apex_edge'],D),walk(['orb_right'],D); m=(a+b)/2; print('two accounts: losing',(m<0).sum(),'avg',round(m.mean(),2),'worst',round(m.min(),1),'grow daily equal',round(np.prod(1+m/100),2),'left alone',round((np.prod(1+a/100)+np.prod(1+b/100))/2,2))
