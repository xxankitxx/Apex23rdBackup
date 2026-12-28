import sys,warnings,numpy as np,pandas as pd; warnings.simplefilter('ignore')
sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B
W='D:/ApexOptions/research/books25dec/agents/03_work/'
FAM='c20_8x c20_9e c20_9h c20_9s c20_9t c20_9v c20_9x c20_9x_r002 c20_9x_r004 c20_9y fr_c20_9y fx_c20_9y lw_c20_9y pgb_c20_9y pm_c20_9y rx_c20_9y st15_c20_9y tp_c20_9y ts_c20_9y'.split()
def book(b0,sp,s,e,ce,exp):     # Leader's exits; returns sale second, sale bid
    end=min(s+(900 if exp else 5400),21600 if exp else 22800)
    if end<=s+5: return s,np.nan
    b=b0[s+1:end+1]; q=sp[s+1:end+1]*(1 if ce else -1); n=np.arange(len(b)); pk=np.maximum(np.maximum.accumulate(np.nan_to_num(b)),e); g=pk/e-1; r=b/e-1
    lp=np.maximum.accumulate(np.where(b>=pk,n,0)); give=np.maximum.accumulate(q)-q
    if exp: fl=np.where(g>=.6,.7*g,np.where(g>=.15,np.maximum(.02,.2*g),-9)); ex=r>=.6
    else:
        u=(g-.25)/.25; fl=np.where(g<.08,-9,np.where(n-lp>=120,np.maximum(.02,.55*g),np.where(g<.25,.02,np.where(g<.5,np.maximum(.02,g*(.45+.25*u)),.7*g))))
        ex=(n>=900)&(g<.08)&(abs(r)<.04)
    fl=np.maximum.accumulate(fl); hit=(r<=-.15)|(give>=(25 if exp else 40))|(r<=fl)|ex; k=np.argmax(hit) if hit.any() else len(b)-1
    k=min(k+1,len(b)-1); return s+1+k,b[k]
def net(D,k,s,px,ce,exp):
    j,x=book(D.bid[k],D.spot,s,px,ce,exp); return (x/px-1)*100-B.FEES,j
def entries():
    T=B.trades(); L=T[T.book.isin(FAM)].copy(); L['exp']=L.dte==0; L['c9y']=L.book=='c20_9y'
    L=L.sort_values(['day','rr','strike','t_in','c9y']); g=(L.groupby(['day','rr','strike']).t_in.diff().fillna(99)>10).cumsum(); L['sig']=g
    own=L[L.c9y].drop_duplicates('sig').set_index('sig')[['net','real_net']].add_prefix('y_')
    w=L.drop_duplicates('sig').set_index('sig').join(own); w['nb']=L.groupby('sig').book.nunique(); w['main']=w.y_net.notna()
    return w.sort_values(['day','t_in']).reset_index(drop=True)
