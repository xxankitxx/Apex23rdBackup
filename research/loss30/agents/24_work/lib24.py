import sys,pickle,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore'); sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L
X,TR,RM=pickle.load(open('days.pkl','rb')); _m=X.groupby('T').V.transform(lambda v:v.shift(1).rolling(8,min_periods=5).median()); X['Vk']=(X.V>_m).astype(float).where(X.V.notna()&_m.notna())   # against the last 8 sessions equally far from expiry
FACTS=['E','T','Y','G','R15','R45','V','W45']; KNOWN=dict(E=0,T=0,Y=0,G=60,R15=900,V=360,R45=2700,W45=2700)
def live():
    """trades of every book in one shape: book day a z s cost"""
    G=[(b,d,r['a'],r['z'],1 if r['rr']=='CE' else -1,r['cost']) for (b,d),v in L._legs().items() for r in v]
    return pd.DataFrame(G,columns='book day a z s cost'.split()).assign(a=lambda x:x.a-900,z=lambda x:x.z-900).sort_values(['book','day','a']).reset_index(drop=True)   # seconds after 09:15
def tag(T):
    m=np.clip((T.a//60).astype(int)-1,0,374).values                      # last finished minute before the purchase
    T['eff']=[TR[d][0][i] for d,i in zip(T.day,m)]; T['rs']=[TR[d][1][i]/RM.at[d,i] if d in RM.index else np.nan for d,i in zip(T.day,m)]; T['withday']=[TR[d][2][i]*s for d,i,s in zip(T.day,m,T.s)]
    return T
def groups(T,min_n=10):
    """copies: 80 % of the same buys (5 s) both ways"""
    T=T.copy(); T['k']=T.day+'|'+T.s.astype(str)+'|'; K={b:{(d,s,int(a)//5+q) for d,s,a in zip(g.day,g.s,g.a) for q in (0,)} for b,g in T.groupby('book') if len(g)>=min_n}; out=[]
    near=lambda A,B:np.mean([(d,s,a) in B or (d,s,a-1) in B or (d,s,a+1) in B for d,s,a in A])
    for b in sorted(K,key=lambda b:(b not in('apex_edge','orb_right','c20_9y','t28_gap','spot_dc12_t12','spot_dc12_t12_first','spot_ft_prem10','m2.0_s0.5','n01_ctl_price','fade_switch'),-len(K[b]))):
        for g in out:
            if near(K[b],K[g[0]])>=.8 and near(K[g[0]],K[b])>=.8: g.append(b); break
        else: out.append([b])
    return out
def mat(T,days): 
    M=T.groupby(['book','day']).cost.apply(lambda v:((1+v/100).prod()-1)*100).unstack(); return M.reindex(columns=days)
def isacct(b): return b.startswith(('conductor','trial_')) or b=='summit_turn'
