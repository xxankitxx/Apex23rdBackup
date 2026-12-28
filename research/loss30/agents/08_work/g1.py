import sys;sys.path.insert(0,'D:/ApexOptions/research/loss30');import tools as L,csv
sys.path.insert(0,'D:/ApexOptions/research/shadow30/agents/08_work')
from lib8 import *
rng=np.random.default_rng(81)
def run2(P,R=None):
    """copy of sim.run(sib y) with C, D or G"""
    if P is None:return None
    b,r,g,exp=P['b'],P['r'],P['g'],P['exp'];f=fl_y(P,'y');sl=r<=-.15
    if R and R[0]=='G' and exp:f=np.maximum.accumulate(np.where(g>=R[1]/100,np.maximum(f,.02),f))
    if R and R[0]=='D':
        c=np.zeros(len(b),int);n=0
        for x in range(len(b)):
            n=n+1 if sl[x] else 0;c[x]=n
        sl=c>=R[1]
        f=np.where(f<-1,f,f)
    c={'SL':sl};trail=P['give']>=P['tr']
    if exp:
        arm=g>=.7;c['PREM']=arm&(b<=P['pk']*.92);trail=trail&~arm
    c['FLOOR']=r<=f
    if R and R[0]=='C' and exp:c['LEVEL']=P['q']<=P['lev']-R[1]
    c['TRAIL']=trail
    A=np.stack(list(c.values()));h=A.any(0);j=int(np.argmax(h)) if h.any() else len(b)-1;why=list(c)[int(np.argmax(A[:,j]))] if h.any() else 'TIME'
    j2=min(j+1,len(b)-1);return (b[j2]/P['e']-1)*100-B.FEES,why,j2+1
def mk(D,k,s,e,ce,exp,K,iv,dte):
    P=prep(D,k,s,e,ce,exp,K,iv,dte)
    if P is None:return None
    q=smooth(D)[max(0,s-603):s-2]*(1 if ce else -1);P['lev']=np.nanmax(q);return P
def deeper(D,s,ce,ex,k0,mn):
    c=[]
    for key,k in D.ix.items():
        q=key.split('|')
        if len(q)==5 and q[1]=='OPT' and q[2]==ex and q[4]==('CE' if ce else 'PE') and D.ask[k,s]>=mn and D.bid[k,s]>0 and D.age[k,s]<8 and (float(q[3])<k0 if ce else float(q[3])>k0):c.append((abs(float(q[3])-k0),k,float(q[3])))
    return min(c) if c else None
RL=[('C',5),('C',10),('C',15),('D',3),('D',5),('D',10),('E',60),('E',80),('E',100),('G',8),('G',10),('G',12),('H',60),('H',180),('H',300)]
F=pd.read_pickle('feat.pkl');rows=[]
def one(src,per,d,D,k,s,e,ce,exp,K,iv,dte,expiry,res,delta,rec):
    P=mk(D,k,s,e,ce,exp,K,iv,dte)
    if P is None:return
    o=run2(P);
    for R in RL:
        n=o
        if R[0] in 'CG' and exp or R[0]=='D':n=run2(P,R)
        elif R[0]=='E' and exp and e<R[1]:
            z=deeper(D,s,ce,expiry,K,R[1])
            if z:n=run2(mk(D,z[1],s,float(D.ask[z[1],s]),ce,exp,z[2],iv,dte))
        elif R[0]=='H' and res>=7:
            g=1 if ce else -1;S=D.spot;m=np.nanmean((D.bid[k,s-65:s-60]+D.ask[k,s-65:s-60])/2);s0=np.nanmean(S[s-65:s-60]);n=None
            for j in range(s+1,min(s+R[1],22000)):
                a=D.ask[k,j]
                if a>0 and a<=1.01*(m+delta*g*(np.nanmean(S[j-5:j])-s0)):n=run2(mk(D,k,j+1,float(D.ask[k,j+1]),ce,exp,K,iv,dte)) if D.ask[k,j+1]>0 else None;break
        rows.append((src,per,d,s,exp,R[0],R[1],o[0],o[1],n[0] if n else 0.,n[1] if n else 'NOBUY',rec))
for d in L.ALL:
    per='last30' if d in L30 else 'early16';X=F[(F.day==d)&F.book.isin(['c20_9y','thr_sis','thr_hw'] if per=='last30' else ['c20_9x'])];D=B.day(d)
    for r in X.itertuples():
        k=D.ix.get(B.key(r));s=D.sec(r.t_in)
        if k is None:continue
        one(r.book,per,d,D,k,s,float(r.ask),r.rr=='CE',r.dte==0,r.strike,r.iv_in,r.dte,r.expiry,r.res if r.res==r.res else 0,abs(r.delta) if r.delta==r.delta else .55,r.cost)
    if len(X) and (X.dte==0).any():
        for _ in range(60):
            s=int(rng.integers(1600,19500));ce=bool(rng.integers(2));z=find(D,s,ce,50,X.expiry.iloc[0])
            if z and D.ask[z[1],s]>5:one('random',per,d,D,z[1],s,float(D.ask[z[1],s]),ce,True,z[2],13,0,X.expiry.iloc[0],0,.6,np.nan)
W=pd.DataFrame(rows,columns='src per day s exp rule x old owhy new nwhy rec'.split());W.to_pickle('g1.pkl')
