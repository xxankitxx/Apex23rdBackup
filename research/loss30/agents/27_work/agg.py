"""rows -> trade table (real, no delay) and day table (all kinds), all-in from Rs 1 lakh each day, whole lots, engine charges"""
import sys;sys.path.insert(0,'D:/ApexOptions/research/loss30/agents/27_work')
import numpy as np,pandas as pd,math
from eng import fee,LOT
W='D:/ApexOptions/research/loss30/agents/27_work/'; src=sys.argv[1]; TR=[];DY=[]
def F(q,bv,sv,n): return 1.18*(20*2*n*math.ceil(q/1800)+q*(bv+sv)*.0003563)+q*(bv*.00003+sv*.0015)
for p in sys.argv[2:]:
    R=pd.read_pickle(W+f'{src}{p}.pkl'); R=R.sort_values(['book','idea','x','kind','draw','day','ti'],kind='stable')
    key=R.groupby(['book','idea','x','kind','draw','day'],observed=True,sort=False).ngroup().values
    # which own-trades have legs in a given setting (for a fair old side)
    c=[R[x].astype(float).values for x in ('gross','money','kind_money','bv','sv')]; n=R.n.values; st=np.flatnonzero(np.r_[True,key[1:]!=key[:-1]]); en=np.r_[st[1:],len(R)]
    B,I,X,KD,DR,D,EX=(R[x].astype(str).values if x not in('draw','exp') else R[x].values for x in ('book','idea','x','kind','draw','day','exp')); ti,to,s=R.ti.values,R['to'].values,R.s.values
    def walk(ix,mon,rec=None):
        cash=1e5;nt=lost=0
        for j in ix:
            m=mon[j]*LOT
            if not (m>0 and np.isfinite(c[0][j])): continue
            g,bv,sv=c[0][j],c[3][j],c[4][j]; L=int(cash//(m+F(LOT,bv,sv,n[j])*.5)) 
            if L<1:
                if rec is not None: rec.append((j,np.nan,np.nan,0)); 
                continue
            pnl=L*LOT*g-F(L*LOT,bv,sv,n[j]); nt+=1; lost+=pnl<=0; 
            if rec is not None: rec.append((j,pnl/L,100*pnl/cash,L))
            cash+=pnl
        return (cash/1e5-1)*100,nt,lost
    own={}
    for a,b in zip(st,en):
        k=(B[a],KD[a],DR[a],D[a])
        if I[a]=='0': own[k]=(a,b)
    for a,b in zip(st,en):
        k=(B[a],KD[a],DR[a],D[a]); real=KD[a]=='real' and DR[a]==0; rec=[] if real else None; ix=range(a,b); good=np.isfinite(c[0][a:b]); r=walk(ix,c[1],rec); kd=walk(ix,c[2]); old=(np.nan,0,0)
        if k in own and KD[a]=='real':
            oa,ob=own[k]
            old=walk([oa+z for z in range(ob-oa) if good[z]] if I[a] in 'ABCD' and ob-oa==b-a else range(oa,ob),c[1])
        DY.append((B[a],I[a],X[a],KD[a],DR[a],D[a],EX[a],*r,b-a-int(good.sum()),kd[0],*old))
        if real: TR+=[(B[j],I[j],X[j],D[j],EX[j],ti[j],to[j],s[j],c[0][j],c[1][j],c[2][j],pl,pc,L) for j,pl,pc,L in rec]
pd.DataFrame(DY,columns='book idea x kind draw day exp pct n lost miss pct_kind old_pct old_n old_lost'.split()).to_pickle(W+f'day_{src}{"".join(sys.argv[2:])}.pkl')
pd.DataFrame(TR,columns='book idea x day exp ti to s gross money kind_money rs_lot pct lots'.split()).to_pickle(W+f'tr_{src}{"".join(sys.argv[2:])}.pkl'); print(len(DY),len(TR))
