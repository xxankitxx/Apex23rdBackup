# two years, plain filler behind the pair and "gap" form (only where it never meets a pair trade is not knowable) -> plain + free-time view
from lib21 import *
import pickle
G,D=pickle.load(open(W+'two.pkl','rb')); PR=('apex_edge','orb_right'); X=['edge_breakout','spot_pb45','spot_dc12_t12','edge_gate_trail','ft_prem10','orbfade','dc12_first','squeeze','false_break','noise_brk','itm_vw','channel','Leader','futures','burst','coin_ft']; r=np.random.default_rng(1); rows=[]; log=[]
for b in X:
    z=[];ad=[];bl=[]; idle=[]
    for d in D:
        B0=dayres(PR,G,d); n=dayres(PR+(b,),G,d); s={(x[2],x[3]) for x in n if x[1]<2}; ad+=[x[0] for x in n if x[1]==2]; bl+=[x[0] for x in B0 if (x[2],x[3]) not in s]; z.append(comp(n)-comp(B0)); log.append(('F1 filler plain (two years)','plain',b,d,round(comp(B0),3),round(comp(n),3),sum(x[1]==2 for x in n)))
        if not any(x[2]<7200 for x in B0) :   # no pair trade by 11:15 (seconds from 09:15)
            f=7200; nx=min([x[2] for x in B0],default=10**9)
            for a,e,c in G.get((b,d),()):
                if a>=f and a<nx: idle.append(c); f=e
    z=np.array(z); h=len(z)//2; q=[z[r.integers(0,len(z),len(z))].mean() for _ in range(1000)]; rows.append((b,len(ad),sum(np.array(ad)<=0),np.mean(ad),len(bl),np.mean(bl) if bl else np.nan,z.mean(),np.percentile(q,5),np.percentile(q,95),z[:h].mean(),z[h:].mean(),len(idle),np.mean(idle) if idle else np.nan))
print(pd.DataFrame(rows,columns='book added lost add_avg blocked blocked_avg day_gain lo hi half1 half2 idle_n idle_avg'.split()).round(2).to_string())
g=[dayres(PR,G,d) for d in D]; print('pair',stats([comp(o) for o in g],[len(o) for o in g],[sum(x[0]<=0 for x in o) for o in g],[sum(x[0] for x in o) for o in g]))
pd.DataFrame(log,columns='idea,setting,book,day,old_day_pct,new_day_pct,changed_trades'.split(',')).to_csv(W+'r_fill2y.csv',index=False)
