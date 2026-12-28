"""Agent 01: buying methods on taped days. Rules in PLAN.md. Writes rows.pkl: one row per trade (real / rand / fall) x setting."""
import sys,warnings,itertools,zlib; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); warnings.filterwarnings('ignore')
import numpy as np,pandas as pd,bench as B
LAG=1; BR={'apex_edge','edge_bracket_only'}; END=15*3600-9*3600; LAST=14.75*3600-9*3600
def S():
    o=[('base',0,0)]
    o+=[('R1',x,t) for x in (1,2,3) for t in (30,60,120)]+[('R2',x,t) for x in (1,2,3) for t in (30,60,120)]
    o+=[('R3',u,t) for u in (.5,1,2) for t in (60,120,300)]+[('R4',p,t) for p in (1,2,3) for t in (60,120,300)]
    return o+[('R5',0,t) for t in (5,15,30)]+[('wait',0,t) for t in (15,30,60,120)]
SET=S()
def fill(D,k,i,sg,s):
    """(second, price) or None = skipped"""
    r,x,t=s; A,b,sp=D.ask[k],D.bid[k],D.spot; T=i+t
    if r=='base': return i,A[i]
    if r=='wait': return T,A[T]
    if r in('R1','R2','R5'):
        L=b[i] if r=='R5' else round(A[i]*(1-x/100)/.05)*.05
        q=np.flatnonzero(A[i+1:T+1]<=L+1e-3)
        if len(q): return i+1+q[0],L
        return None if r=='R1' else (T,A[T])
    if r=='R3': z=b[i:T+1]; q=np.flatnonzero(z>=np.fmin.accumulate(z)*(1+x/100))
    else: z=sg*sp[i:T+1]; q=np.flatnonzero(z>=np.fmin.accumulate(z)+x)
    j=(i+q[0] if len(q) else T)+LAG      # the order goes in one second after the turn is seen, as the book's own fill does
    return j,A[j]
def walk(D,k,j,e,out=None):
    """sale second, net %, why. out = fixed sale second"""
    L,b=D.ltp[k],D.bid[k]
    if out is not None: t=min(max(out,j+1),B.N-1); w='OWN'
    else:
        t=min(j+1800,END); z=L[j+1:t+1]/e-1; q=np.flatnonzero((z>=.2)|(z<=-.1)); w='TIME'
        if len(q): t=j+1+q[0]; w='TARGET' if z[q[0]]>0 else 'STOP'
    return t,(b[t]/e-1)*100-B.FEES,w
def main():
    T=B.trades(); T=T[T.book.isin(BR|{'spot_pb45','random_entry'})|T.book.str.startswith('t28_')].copy(); J=pd.read_csv('journal.csv')
    T=T.merge(J[['day','book','t_in','ep','trig_t','trig']],on=['day','book','t_in'],how='left'); T['g']=T.book.where(~T.book.str.startswith('t28_'),'t28')
    T=T.drop_duplicates(['g','day','rr','strike','t_in','t_out']); out=[]; dip=[]
    for day,x in T.groupby('day'):
        D=B.day(day); C=[(k,key.split('|')) for key,k in D.ix.items() if '|OPT|' in key]; rng=np.random.default_rng(zlib.crc32(day.encode()))
        for r in x.itertuples():
            k=D.ix[B.key(r)]; i,o=D.sec(r.t_in),D.sec(r.t_out); sg=1 if r.rr=='CE' else -1; br=r.g in BR
            if not(D.ask[k,i]>0 and D.bid[k,i]>0) or i>LAST+600: continue
            def add(kind,k,i,o,n):
                A=D.ask[k]
                if i+301>=B.N: return
                w=A[i+1:i+301]/A[i]-1; m=(D.bid[k]+D.ask[k])/2
                dip.append(dict(kind=kind,g=r.g,ep=r.ep,day=day,n=n,fall=(D.ltp[k,i]/D.ltp[k,i-120]-1)*100,**{f'lo{h}':100*min(0,np.nanmin(w[:h])) for h in(30,60,120,300)},**{f'hi{h}':100*max(0,np.nanmax(w[:h])) for h in(30,60,120,300)},**{f'av{h}':100*(m[i+h]/m[i]-1) for h in(30,60,120,300)}))
                for s in SET:
                    f=fill(D,k,i,sg,s)
                    if f is None or not f[1]>0: out.append((kind,r.g,r.ep,day,n,i,s,np.nan,np.nan,0.,'SKIP',r.rr,r.strike)); continue
                    t,y,why=walk(D,k,f[0],f[1],None if br else o); out.append((kind,r.g,r.ep,day,n,i,s,f[0]-i,100*(f[1]/A[i]-1),y,why,r.rr,r.strike))
            n=r.Index; add('real',k,i,o,n)
            if r.g=='random_entry' : continue
            off=r.strike-D.spot[i]; fl=(D.ltp[k,i]/D.ltp[k,i-120]-1)*100; hold=o-i
            cand=[(q,float(p[3])) for q,p in C if p[4]==r.rr and p[2]==str(r.expiry)]
            def pick(j):
                q,K=min(cand,key=lambda c:abs(c[1]-D.spot[j]-off)); 
                return q if abs(K-D.spot[j]-off)<=60 and D.ask[q,j]>0 and D.age[q,j]<=5 and D.bid[q,j]>0 and D.ltp[q,j-120]>0 else None
            got=gf=0
            for j in rng.integers(900+600,int(LAST),400):
                j=int(j); q=pick(j)
                if q is None: continue
                if got<5: add('rand',q,j,min(j+hold,END),n); got+=1
                f2=(D.ltp[q,j]/D.ltp[q,j-120]-1)*100
                if gf<3 and fl<-.5 and 2*fl<=f2<=fl/2: add('fall',q,j,min(j+hold,END),n); gf+=1
                if got>=5 and (gf>=3 or fl>=-.5): break
    pd.DataFrame(out,columns='kind g ep day n i s wait dp net why rr K'.split()).to_pickle('rows.pkl'); pd.DataFrame(dip).to_pickle('dip.pkl')
    print(len(out),len(dip))
if __name__=='__main__': main()
