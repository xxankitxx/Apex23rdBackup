from lib17 import *
import pickle
T=pd.concat([Q.t30(),Q.early()]); R=T[T.book=='spot_orb45']
def rebuild(day,hi=None,lo=None,lag=1,stop=10.):
    D=B.day(day); sp=D.spot; w=sp[S(9,15):S(10,0)+1]; h=float(np.nanmax(w)) if hi is None else hi; l=float(np.nanmin(w)) if lo is None else lo
    out=[]; done=set(); i=S(10,0)+1
    while i<S(14,45):
        s=sp[i]; d=1 if s>h else -1 if s<l else 0
        if not d or d in done or D.age[D.ix[B.SPOT],i]>5: i+=1; continue
        done.add(d); k=pick(D,i,'CE' if d>0 else 'PE')
        if k is None: out.append((day,d,hms(i),None,np.nan,0,'NOKEY',i)); i+=1; continue
        r=orb_walk(D,k,i+lag,d,h,l,stop); out.append((day,d,hms(i),k[-8:],round(r[0],2),r[1],r[2],i)); i=r[1]
    return out
if __name__=='__main__':
    allr=[]; 
    eng={}
    import re
    for day in DAYS:
        D=B.day(day); w=D.spot[S(9,15):S(10,0)+1]; h,l=float(np.nanmax(w)),float(np.nanmin(w))
        x=R[R.day==day].sort_values('t_in'); m=rebuild(day); allr+=m; rec=[]
        off=0
        for _,r in x.iterrows():
            v=float(re.search(r'(?:high|low) ([\d.]+)',r.why).group(1)); off=max(off,abs(v-(h if r.rr=='CE' else l))); rec.append((r.rr,int(r.strike),hms(D.sec(r.t_in)),round(r.cost,1),r.reason[:12]))
        print(day,'OFF' if off>1 else 'ok',round(off,1),'| rec',rec,'| mine',[(a[1],a[2],a[3],a[4],a[6]) for a in m])
        eng[day]=off
    pickle.dump((allr,eng),open('b1.pkl','wb'))
    M=pd.DataFrame(allr,columns='day d t key cost out why i'.split())
    for nm,ds in (('30',Q.L30),('16',Q.E16)):
        a=M[M.day.isin(ds)&M.cost.notna()]
        print(nm,'trades',len(a),'lost',(a.cost<=0).sum(),'avg',a.cost.mean().round(2),'w/o 8 Dec',a[a.day!='2026-12-08'].cost.mean().round(2),'lost',(a[a.day!='2026-12-08'].cost<=0).sum(),'w/o 3 Dec',a[a.day!='2026-12-03'].cost.mean().round(2),'w/o best2',(a.cost.sum()-a.cost.nlargest(2).sum())/(len(a)-2),'nokey',M[M.day.isin(ds)].cost.isna().sum())
        g=a.groupby('day').cost.apply(lambda v:((1+v/100).prod()-1)*100); print('  losing days',(g<=0).sum(),'of',len(g))
        rng=np.random.default_rng(1); u=[x.values for _,x in a.groupby('day').cost]; b=[np.concatenate([u[j] for j in rng.integers(0,len(u),len(u))]).mean() for _ in range(3000)]; print('  90% range',np.percentile(b,[5,95]).round(2))
