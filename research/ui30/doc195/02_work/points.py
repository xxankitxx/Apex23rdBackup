import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import numpy as np,pandas as pd,math,sys
W='research/ui30/doc195/02_work/'; S=pd.read_pickle(W+'acct2.pkl'); Z=np.load(W+'hold.npz'); X=Z['x']; off=Z['off']; meta=Z['meta']; at={int(m[0]):n for n,m in enumerate(meta)}
def fee(p,q,day,buy):
    cap=3510 if day<'2026-11-02' else 1755; v=p*q
    return 1.18*(20*math.ceil(q/cap)+.0003563*v)+v*(.00003 if buy else .0015)
def one(r,maxage=0):
    n=at[r.Index]; x=X[off[n]:off[n+1]].astype(float); _,i,j,a,base=meta[n]; q=float(r.qty); tf=r.tf; p=float(r.fill_entry if tf else r.entry); to=r.t_out if r.t_out==r.t_out else r.t_in+r.hold_s
    sold=float(r.fill_exit if tf else r.exit); buyf=fee(p,q,r.day,True)
    o={'out':float(r.net_rs) if tf else (sold-p)*q-buyf-fee(sold,q,r.day,False),'paid':p,'q':q}
    o['need']=max(0,-o['out']/q); o['outpct']=100*o['out']/(p*q)
    b,bq,k,kq=np.round(x[:,1],2),x[:,2],np.round(x[:,3],2),x[:,4]
    with np.errstate(invalid='ignore'): two=(b>0)&(k>=b)&(bq>0)&(kq>0)&(k<=b*1.05); good=two&(x[:,5]<=maxage)
    sec=np.arange(len(x))+a; t=sec+base+1-r.t_in; inn=(sec>i)&(sec<j); m=good&inn
    g=lambda bb:(bb-p)*q-buyf-np.array([fee(z,q,r.day,False) for z in np.atleast_1d(bb)])
    o['bid0']=float(r.entry_bid) if r.entry_bid==r.entry_bid else np.nan; o['mark0']=100*g(o['bid0'])[0]/(p*q) if o['bid0']>0 else np.nan
    ri=i-a; o['marki']=100*g(b[ri])[0]/(p*q) if 0<=ri<len(b) and two[ri] else np.nan
    o['n']=int(m.sum()); o['opp']=int(inn.sum()); o['two']=int((two&inn).sum())
    if not m.any(): return o
    bb,tt,net=b[m],t[m],g(b[m]); size=bq[m]>=q; ask=k[m]; asz=kq[m]>=q; gross=100*(bb/p-1)
    o.update(first=100*net[0]/(p*q),first_t=tt[0],best=net.max(),worst=net.min(),hi=gross.max(),lo=gross.min())
    if size.any(): o.update(sbest=net[size].max(),shi=gross[size].max(),sfirst=net[size][0],sfirst_t=tt[size][0])
    for h in (5,15,30,60,120,300,600):
        z=np.searchsorted(tt,h,'right')-1
        if to-r.t_in>=h and z>=0 and tt[z]>=h-3: o[f'm{h}']=net[z]
    ts,ns=tt[size],net[size]; z=np.searchsorted(ts,60,'right')-1
    if to-r.t_in>=60 and z>=0 and ts[z]>=57: o['s60']=ns[z]
    f=asz&(tt<=60)
    if f.any(): o['minask']=ask[f].min(); o['cheap']=bool((ask[f]<p-.001).any()); o['offset']=p-o['minask']>=o['need']
    return o
S['ledger_gap']=S.gapb
rep=~(S.near_rep.abs()<=1); old=S.trade_age_in.astype(float)>3600
S['bad2']=rep|old|S.f_share|S.f_gap|S.f_late|S.gapb
def build(maxage=0):
    R=pd.DataFrame([one(r,maxage) for r in S.itertuples()],index=S.index); R['day']=S.day; R['t_in']=S.t_in; R['bad']=S.bad; R['bad2']=S.bad2; return R
def five(R,name):
    win,los=R[R.out>0],R[R.out<0]; o={}
    o['trades']=len(R); o['winners']=len(win); o['losers']=len(los); o['winner share %']=round(100*len(win)/len(R),1); o['sum Rs']=round(R.out.sum())
    o['1 first mark red, winners']=f'{int((win["first"]<0).sum())}/{int(win["first"].notna().sum())} = {100*(win["first"]<0).sum()/win["first"].notna().sum():.1f}%'
    o['1 first mark red, losers']=f'{int((los["first"]<0).sum())}/{int(los["first"].notna().sum())} = {100*(los["first"]<0).sum()/los["first"].notna().sum():.1f}%'
    o['1 median first mark, winners']=round(win['first'].median(),2); o['1 median first mark, losers']=round(los['first'].median(),2)
    n=R[R.s60<0]; pz=R[R.s60>=0]; o['2 red at 60 s on full size']=len(n); o['2 of these lost']=f'{int((n.out<0).sum())} = {100*(n.out<0).mean():.0f}%'; o['2 real exit minus mark Rs']=round((n.out-n.s60).sum()); o['2 same, biggest left out']=round((n.out-n.s60).sum()-(n.out-n.s60).max())
    o['2 not red at 60 s']=len(pz); o['2 of these lost ']=f'{int((pz.out<0).sum())} = {100*(pz.out<0).mean():.0f}%'
    o['3 losers never green']=int((los.best<=0).sum()); o['3 small green, peak <5%']=int(((los.best>0)&(los.hi<5)).sum()); o['3 losers that reached +5%']=int((los.hi>=5).sum()); o['3 same on full size']=int((los.shi>=5).sum())
    s=los[los.minask.notna()]; o['4 losers with a sized ask']=len(s); o['4 cheaper seen']=int(s.cheap.astype(bool).sum()); o['4 enough to erase the loss']=int(s.offset.astype(bool).sum())
    d=[(g.sort_values('t_in').out.cumsum().max(),g.out.sum()) for _,g in R.groupby('day')]; o['5 days']=len(d); o['5 days ever above zero']=sum(a>0 for a,_ in d); o['5 of these ended at or below zero']=sum(a>0 and b<=0 for a,b in d)
    return pd.Series(o,name=name)
if __name__=='__main__':
    R=build(); R.to_pickle(W+'R.pkl'); T=[five(R,'all 334'),five(R[~R.bad],'document screen'),five(R[~R.bad2],'repaired screen'),five(R[R.bad],'removed by document'),five(R[R.bad2],'removed by repaired')]
    pd.set_option('display.width',260); print(pd.concat(T,axis=1).to_string())
    G=pd.read_csv('docs/195G_ACCOUNT_FILLS_25DEC.csv',usecols=['session','book','row','outcome_rs','first_net_pct','best_net_rs','size_best_net','discount_needed','min_size_ask_60']); K=G.set_index(['session','book','row']).reindex(pd.MultiIndex.from_frame(S[['day','book','row']]))
    for a,b in (('out','outcome_rs'),('first','first_net_pct'),('best','best_net_rs'),('sbest','size_best_net'),('need','discount_needed'),('minask','min_size_ask_60')): print(a,'largest difference from 195G',round(float(np.nanmax(np.abs(R[a].values-K[b].values))),5))
