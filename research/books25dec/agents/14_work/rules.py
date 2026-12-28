import pandas as pd,numpy as np,warnings; warnings.filterwarnings('ignore')
R=pd.read_pickle('R2.pkl'); G=pd.read_pickle('G2.pkl'); G=G[G.r<4]; rng=np.random.default_rng(3)
RULES=[('R1',n) for n in(5,15,30,60)]+[('R2',k) for k in(1,2,3,5,10,20)]+[('R3',n) for n in(15,30)]+[('R4',n) for n in(5,15,30)]+[('R5',l) for l in(2,3,5)]
def keep(rule,a,g):
    k,p=rule; out=np.zeros(len(a),bool); cur=None
    for n,(gi,i,j,rr,st,x,ask,bid) in enumerate(a):
        if gi!=cur: cur=gi; ls={}; last={}; cnt=0; run=0
        ok=True
        if k=='R1': ok=i-ls.get(rr,-1e9)>p*60
        elif k=='R4': ok=i-ls.get('PE' if rr=='CE' else 'CE',-1e9)>p*60
        elif k=='R2': ok=cnt<p
        elif k=='R5': ok=run<p
        elif k=='R3':
            z=last.get((st,rr)); ok=not(z and i-z[0]<=p*60 and ask>z[1])
        if ok:
            out[n]=True; cnt+=1; last[(st,rr)]=(j,bid)
            if x<=0: ls[rr]=j; run+=1
            else: run=0
    return out
def prep(X,keys):
    X=X.sort_values(keys+['i']).reset_index(drop=True); gi=X.groupby(keys,sort=False).ngroup().values
    return X,list(zip(gi,X.i.values,X.j.values,X.rr.values,X.strike.values,X.real_net.values,X.buy_ask.values,X.sell_bid.values))
BK=['s03_recruit','n06_ctl_breadth','fade_switch','n02_ctl_mr','n01_ctl_price','n01_ctl_flow','n02_relax','spot_dc12_t12_first','spot_ft_prem10','spot_dc12_t12','p05_adaptive','p02_clock','p02_ctl_mom','p02_top1','premium_momentum','s01_transmit','t28_all','t28_fill','adv_expand','edge_breakout','edge_bracket_only','spot_dual','c20_9y','c20_8x','fx_c20_9y','straddle_spike','random_entry']
rows=[]
for b in BK:
    x,a=prep(R[R.book==b],['day']); y,c=prep(G[G.book==b],['r','day']); odd=x.day.str[-2:].astype(int)%2==1
    for r in RULES:
        k=keep(r,a,0); q=keep(r,c,0); m=~k; f=x.real_net
        d=pd.DataFrame(dict(day=x.day,m=m,f=f)); v=d.groupby('day').apply(lambda z:pd.Series([z.f[z.m].sum(),z.m.sum(),z.f[~z.m].sum(),(~z.m).sum()])).values
        s=v[rng.integers(0,len(v),(800,len(v)))].sum(1); lo,hi=np.nanpercentile(s[:,2]/s[:,3]-(s[:,0]+s[:,2])/(s[:,1]+s[:,3]),[2.5,97.5]) if m.sum()>9 else(np.nan,np.nan)
        rows.append(dict(book=b,rule=r[0],p=r[1],n=len(x),refused=m.sum(),win=(f[m]>0).sum(),lose=(f[m]<=0).sum(),big=(f[m]>=10).sum(),ref_avg=f[m].mean(),kept_avg=f[k].mean(),all_avg=f.mean(),gain=f[k].mean()-f.mean(),lo=lo,hi=hi,odd=f[k&odd].mean()-f[odd].mean(),even=f[k&~odd].mean()-f[~odd].mean(),slid=y.real_net[q].mean()-y.real_net.mean(),tot0=f.sum(),tot1=f[k].sum()))
A=pd.DataFrame(rows); A.to_csv('rules.csv',index=False); pd.set_option('display.width',240,'display.max_rows',600)
print('books made profitable after costs by a rule, both halves better:'); print(A[(A.kept_avg>0)&(A.odd>0)&(A.even>0)&(A.refused>20)].round(2).to_string(index=False))
print('range above zero:'); print(A[A.lo>0].round(2).to_string(index=False)); print('range below zero',(A.hi<0).sum(),'of',A.lo.notna().sum())
print('per rule over books: books better / worse, mean gain, slid gain'); print(A[A.refused>9].groupby(['rule','p']).agg(books=('gain','size'),better=('gain',lambda v:(v>0).sum()),both=('odd',lambda v:0),gain=('gain','median'),slid=('slid','median'),refused=('refused','sum'),win=('win','sum'),lose=('lose','sum'),big=('big','sum')).round(3).to_string())
# choose on one half, judge on the other
for r,g in A.groupby('rule'):
    o=[];e=[]
    for b,z in g[g.refused>9].groupby('book'): o.append(z.loc[z.odd.idxmax(),'even']); e.append(z.loc[z.even.idxmax(),'odd'])
    print(r,'chosen on odd judged even: median %+.2f better in %d of %d | reverse %+.2f %d of %d'%(np.median(o),sum(np.array(o)>0),len(o),np.median(e),sum(np.array(e)>0),len(e)))
# Leader family, distinct trades
f=R[R.book.str.match(r'^(c20_|ts_c20|st15|tp_c20|lw_c20|pgb|pm_c20|fr_c20|rx_c20)')]
f['m15']=f.since<=15; f['m60']=f.since<=60
f['dear']=(f.strike==f.p_strike)&(f.rr==f.p_rr)&(f.gap<=15)&(f.buy_ask>f.p_sell_bid)
g=f.sort_values('book').groupby(['day','rr','strike','i','j']).agg(x=('real_net','first'),m15=('m15','max'),m60=('m60','max'),dear=('dear','max')).reset_index()
for c in('m15','m60','dear'): a=g[g[c]]; o=g[~g[c]]; print('Leader family distinct',c,len(a),a.day.nunique(),'days',round(a.x.mean(),2),'won',(a.x>0).sum(),'| others',len(o),round(o.x.mean(),2),'| by day',a.groupby('day').x.agg(['size','sum']).round(0).values.tolist())
