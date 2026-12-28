import pandas as pd,numpy as np,warnings; warnings.filterwarnings('ignore')
pd.set_option('display.width',240,'display.max_rows',300,'display.max_columns',40)
R=pd.read_pickle('R.pkl'); R=R[~R.fault]; G=pd.read_pickle('G.pkl')
RI=['t28_','lvl_','spot_dual','edge_','m1.5','m2','gap','fade_switch_r','spot_dc12_t12_','n01_ctl_price_ind']
def marks(X,keys):
    X=X.sort_values(keys+['i']); g=X.groupby(keys,sort=False)
    for c in('j','rr','strike','real_net','sell_bid'): X['p_'+c]=g[c].shift()
    X['pp_rr']=g['rr'].shift(2); X['pp_j']=g['j'].shift(2)
    X['no']=g.cumcount()+1; X['gap']=(X.i-X.p_j)/60
    # last LOSS on the same side
    l=np.where(X.real_net<=0,X.j,np.nan).astype(float)
    for s in('CE','PE'): X['q']=np.where(X.rr==s,l,np.nan); X['q']=X.groupby(keys,sort=False)['q'].shift(); X['l_'+s]=X.groupby(keys,sort=False)['q'].ffill()
    X['since']=(X.i-np.where(X.rr=='CE',X.l_CE,X.l_PE))/60; X['since_opp']=(X.i-np.where(X.rr=='CE',X.l_PE,X.l_CE))/60
    return X
R=marks(R.reset_index(drop=True),['day','book']); G=marks(G.reset_index(drop=True),['day','book','r']); R.to_pickle('R2.pkl'); G.to_pickle('G2.pkl')
rng=np.random.default_rng(1)
def ci(x,col='real_net',n=1000):
    a=x.groupby('day')[col].agg(['sum','size']).values
    if len(a)<3: return (np.nan,np.nan)
    q=a[rng.integers(0,len(a),(n,len(a)))].sum(1); return tuple(np.percentile(q[:,0]/q[:,1],[2.5,97.5]))
A=[]
for b,x in R.groupby('book'):
    if len(x)<60: continue
    y=G[G.book==b]; c=x.mid-x.real_net-.30
    A.append(dict(book=b,n=len(x),days=x.day.nunique(),pd=len(x)/x.day.nunique(),before=x.mid.mean(),spread=c.mean(),after=x.real_net.mean(),slid_before=y.mid.mean(),slid_after=y.real_net.mean(),lo=ci(x)[0],hi=ci(x)[1],blo=ci(x,'mid')[0],bhi=ci(x,'mid')[1],hold=((x.j-x.i)/60).median(),lossdays=(x.groupby('day').real_net.sum()<0).sum(),cost_day=((c+.3).sum()/x.day.nunique())))
A=pd.DataFrame(A).sort_values('pd',ascending=False); print('Q1'); print(A.round(2).to_string(index=False)); A.to_csv('q1.csv',index=False)
