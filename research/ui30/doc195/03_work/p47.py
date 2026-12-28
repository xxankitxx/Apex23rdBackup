from core import *
from collections import defaultdict
S=[t for t in load(lambda m:m['acct']) if t.screen]
def resample(x,w=None,B=20000,seed=3):
    """x: list of (day,value[,weight]); whole days drawn with replacement; returns the sum's and the mean's 95 % range"""
    d=defaultdict(list)
    for day,v in x: d[day].append(v)
    k=sorted(d); s=np.array([sum(d[i]) for i in k]); n=np.array([len(d[i]) for i in k]); r=np.random.default_rng(seed).integers(0,len(k),(B,len(k)))
    S_=s[r].sum(1); N=n[r].sum(1); return np.percentile(S_,[2.5,97.5]),np.percentile(S_/N,[2.5,97.5]),(S_>0).mean(),len(k)
for h in (60,):
    X=[(t,at(t,h,True)) for t in S]; X=[(t,v) for t,v in X if v is not None and v<0]
    c=[(t.day,t.net-v) for t,v in X]; tot=sum(v for _,v in c); print(h,'n',len(X),'days',len({d for d,_ in c}),'won',sum(t.net>0 for t,_ in X),'sum',round(tot,1))
    byd=defaultdict(float)
    for d,v in c: byd[d]+=v
    a=sorted((tot-v,d,v) for d,v in byd.items()); print('leave one DAY out: lowest',[(d,round(l),round(v)) for l,d,v in a[:4]],'highest',[(d,round(l),round(v)) for l,d,v in a[-4:]],'negative after leaving out',sum(l<0 for l,_,_ in a),'of',len(a))
    b=sorted((tot-(t.net-v),t.day,t.m['time_in'],t.m['rr'],round(t.net-v),round(v),round(t.net)) for t,v in X); print('leave one TRADE out: lowest',b[:5]); print('   highest',b[-3:],'negative after leaving out',sum(z[0]<0 for z in b),'of',len(b))
    r=resample(c); print('95 % range of the sum',r[0].round(),'share of draws above zero',r[2],'days',r[3])
    pc=[(t.day,100*(t.net-v)/t.cost) for t,v in X]; r2=resample(pc); print('per trade, % of price paid: mean',round(np.mean([v for _,v in pc]),2),'95 %',r2[1].round(2),'median',round(np.median([v for _,v in pc]),2))
    srt=sorted((v for _,v in c),reverse=True); print('top five',[round(v) for v in srt[:5]],'sum of the other 75',round(sum(srt[5:])),'sum without top 1,2,3',[round(sum(srt[i:])) for i in (1,2,3)])
    print('up days/down days',sum(v>0 for v in byd.values()),sum(v<0 for v in byd.values()))
    # non negative ones, and the difference between the two groups
    Y=[(t,at(t,h,True)) for t in S]; Y=[(t,v) for t,v in Y if v is not None and v>=0]; c2=[(t.day,t.net-v) for t,v in Y]; r3=resample(c2); print('nonneg n',len(Y),'sum',round(sum(v for _,v in c2)),'95 %',r3[0].round()); pc2=[(t.day,100*(t.net-v)/t.cost) for t,v in Y]; print('   % of paid mean',round(np.mean([v for _,v in pc2]),2),resample(pc2)[1].round(2))
    # like for like: the sale also at the archived bid (last eligible quote in the exit second or up to 3 s before; else first within 5 s after)
    L=[];miss=0;how=defaultdict(int);diff=[]
    for t,v in X:
        e=int(t.to)-t.m['base']; k=np.where(t.ok&(t.s<=e)&(t.s>=e-3))[0]; k2=np.where(t.ok&(t.s>e)&(t.s<=e+5))[0]
        i=k[-1] if len(k) else k2[0] if len(k2) else None
        if i is None: miss+=1; continue
        how['full' if t.bq[i]>=t.q else 'top bid smaller than the order']+=1
        b_=t.bid[i]; n_=(b_-t.paid)*t.q-t.buyfee-leg(b_,t.q,t.day,False); L.append((t.day,n_-v)); diff.append((t.net-n_,t.day,t.m['time_in'],t.sold,b_))
    print('sale at the bid of the exit second: n',len(L),'missing',miss,dict(how),'sum',round(sum(v for _,v in L)),'95 %',resample(L)[0].round(),'recorded sale minus bid sale, total Rs',round(sum(z[0] for z in diff)),'median Rs',round(np.median([z[0] for z in diff]))); print('   biggest gaps',sorted(diff)[-4:],sorted(diff)[:3])
    # how persistent
    per=[(t,v,bool((t.mark[(t.t<=h)]<0).all()),float((t.mark[(t.t<=h)]<0).mean())) for t,v in X]; al=[z for z in per if z[2]]; no=[z for z in per if not z[2]]
    print('red at EVERY mark up to 60 s:',len(al),'won',sum(z[0].net>0 for z in al),'| had been green at some mark:',len(no),'won',sum(z[0].net>0 for z in no))
for h in (15,30,60,120,300):
    for full in (False,True):
        X=[(t,at(t,h,full)) for t in S]; X=[(t,v) for t,v in X if v is not None and v<0]; pc=[(t.day,100*(t.net-v)/t.cost) for t,v in X]; rs=[(t.day,t.net-v) for t,v in X]; r=resample(pc); q=resample(rs)
        print(h,'full' if full else 'top','n',len(X),'mean change % of paid',round(np.mean([v for _,v in pc]),2),r[1].round(2),'Rs sum',round(sum(v for _,v in rs)),q[0].round())
