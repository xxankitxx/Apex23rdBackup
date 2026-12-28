import sys,os; O='D:/ApexOptions/research/shadow30/agents/05_work'; os.chdir(O); sys.path[:0]=[O]
from lib import *
import datetime
W='D:/ApexOptions/research/loss30/agents/05_work/'
pd.set_option('display.width',280,'display.max_columns',60)
D=pd.read_pickle(W+'D.pkl'); G=pd.read_pickle(W+'G.pkl'); D['books']=D.trade.map(G.groupby('trade').book.agg(lambda v:','.join(x[4:] for x in sorted(set(v)))))
D['setup']=D.day+D.rr+D.t_in.round().astype(str)
hh=lambda t:datetime.datetime.utcfromtimestamp(t+19800).strftime('%H:%M:%S')
def show(x,title):
    print('\n##',title); n=0; seen=set()
    for r in x.itertuples():
        if r.setup in seen: continue
        seen.add(r.setup); n+=1
        if n>6: break
        M=Day2(r.day); T=M.D; i=T.sec(r.t_in); j=T.sec(r.t_out); k=T.ix[B.key(r)]; s=1 if r.rr=='CE' else -1; S=T.spot
        g0=M.gr(k,r.strike,r.rr,i-60); f=M.fwd(i-1); f0=M.fwd(i-60); m0=M.mid(k,i-60); lag=None
        if g0 and m0: dF=f-f0; lag=100*((m0+g0['delta']*dF+.5*g0['gamma']*dF*dF+g0['theta'])/T.ask[k,i]-1)
        w=lambda q:(S[min(i+q,B.N-1)]-S[i])*s
        path=' '.join(f"{q}s:{(T.bid[k,i+q]/T.ask[k,i]-1)*100:+.1f}" for q in (1,5,15,30,60,120,300,600))
        print(f"{r.day} {hh(r.t_in)}-{hh(r.t_out)} {int(r.strike)}{r.rr} {r.kind} dte{r.dte} ask {r.ask:.2f} exit {r.exit:.2f} cost {r.cost:+.1f} peak {r.peak_bid:+.1f}@{r.t_peak:.1f}m low {r.low_bid:+.1f} | dear {r.dear_n} p30 {r.prem30} p60 {r.prem60} p300 {r.prem300} avg10 {r.vs_avg10} slip {r.slip_pct:+.2f} sprd {r.spread_pct:.2f} ivr {r.iv_rise} lagcheap {lag if lag is None else round(lag,2)} | after10 {r.after10}")
        print(f"   nifty our way: before60 {-w(-60):+.0f} before300 {-w(-300):+.0f} after 5s {w(5):+.0f} 15s {w(15):+.0f} 30s {w(30):+.0f} 60s {w(60):+.0f} 300s {w(300):+.0f} 900s {w(900):+.0f} | {path}\n   {r.reason[:60]} | {r.why[:120]} | {r.books}")
L=D[(D.period=='last30')&~((D.day=='2026-12-24')&(D.minute>=214))]
for k in ('pullback','expiry','filler'):
    x=L[L.kind==k]
    show(x[x.how=='STRAIGHT'].sort_values('cost'),k+' STRAIGHT worst')
    show(x[(x.cost<=0)&x.dear].sort_values(['dear_n','cost'],ascending=[False,True]),k+' DEAR losers')
    show(x[x.cost<=0].sort_values('peak_bid',ascending=False),k+' GIVE BACKS')
