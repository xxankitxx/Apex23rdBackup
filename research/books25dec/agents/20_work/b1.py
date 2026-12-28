import sys; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B,numpy as np,pandas as pd,datetime as dt
T=B.trades(); T=T[T.day>='2026-10-21']; m=lambda s:round(float(s.mean()),2); md=lambda s:round(float(s.median()),2)
g=lambda n:T[T.book==n]
hm=pd.to_datetime(T.t_in,unit='s',utc=True).dt.tz_convert('Asia/Kolkata'); T['hm']=hm.dt.strftime('%H:%M:%S')
a=g('apex_edge'); print('01 trades/days',len(a),a.day.nunique(),'real_net',m(a.real_net),'lost',(a.real_net<=0).sum(),'dip60,120 median',md(a.dip60),md(a.dip120),'never 2% cheaper in 60s',(a.dip60>-2).sum(),'of them won',((a.dip60>-2)&(a.real_net>0)).sum())
f=a[a.dip60<=-2]; print('   filled avg real_net',m(f.real_net),'missed avg',m(a[a.dip60>-2].real_net))
o=g('spot_orb45'); print('02',len(o),o.day.nunique(),'prem60',m(o.prem60),md(o.prem60),'over mid',m(o.over_mid_pct),md(o.over_mid_pct),'dip120',md(o.dip120),'recorded losers',(o.net<=0).sum())
c=g('c20_9y'); e=c[c.dte==0]; n=c[c.dte>0]; print('03',len(c),len(e),e.day.nunique(),'prem120 mean',m(e.prem120),m(n.prem120),'median',md(e.prem120),'dip120',md(e.dip120),md(n.dip120),'net sum',round(e.net.sum()),round(n.net.sum()),'real',round(e.real_net.sum()),round(n.real_net.sum()))
for lo,hi in((-99,15),(15,30),(30,999)):
    q=e[(e.prem120>=lo)&(e.prem120<hi)]; print('    jump',lo,hi,len(q),(q.net<=0).sum(),m(q.net))
x=T.assign(k=T.strike.astype(str)+T.rr+T.t_in.round(1).astype(str)+T.t_out.round(1).astype(str))
noacc=~T.book.str.contains('conductor|trial_')
d=x[noacc].drop_duplicates(['day','k']); print('07 distinct',len(d),'own ret less nothing',m(d.ret),'net',m(d.net),'real_net',m(d.real_net)); q=T[noacc].groupby('book')[['ret','real_net']].sum(); print('   books up by own record',(q.ret>0).sum(),'of',len(q),'of those down really',((q.ret>0)&(q.real_net<=0)).sum())
u=a[a.peak_bid>=5]; print('08 up5',len(u),'lost',(u.real_net<=0).sum(),'up10',(a.peak_bid>=10).sum(),((a.peak_bid>=10)&(a.real_net<=0)).sum())
print('09 orb up5/lost',(o.peak_bid>=5).sum(),((o.peak_bid>=5)&(o.net<=0)).sum(),'avg peak',m(o.peak_bid),'avg sale',m(o.ret))
for z,q in(('before 21 Nov',c[c.day<'2026-11-21']),('since',c[c.day>='2026-11-21'])): w=q[q.peak_bid>=10]; print('10',z,'up10',len(w),'lost',(w.net<=0).sum(),'expiry share of losers',(w[w.net<=0].dte==0).sum())
s=a[a.reason.fillna('').str.startswith('STOP')&a.reason.str.contains('premium')]; print('12 pullback premium stops',len(s),'avg ret',m(s.ret),'past -10:',m(-10-s.ret))
t=a[a.reason.fillna('').str.startswith('TARGET')]; print('13 pullback targets',len(t))
px=[]
for r in t.itertuples():
    D=B.day(r.day); k=D.ix.get(B.key(r)); i=D.sec(r.t_out)
    if k is not None and i+600<N if (N:=22000) else 0:
        b0,b1=D.bid[k,i],D.bid[k,min(i+600,24599)]
        if b0>0 and b1>0: px.append((b1/b0-1)*100)
print('   10 min after',len(px),round(np.mean(px),1),'median',round(np.median(px),1),'se',round(np.std(px)/len(px)**.5,1))
fx=g('fx_c20_9y').sort_values('t_in'); rep=0
for dd,q in fx.groupby('day'):
    q=q.reset_index(drop=True)
    for i in range(1,len(q)): rep+= q.t_in[i]-q.t_out[i-1]<58 
print('14 fx trades',len(fx),'bought again inside 58 s',rep); s3=g('s03_recruit'); print('   s03',len(s3),m(s3.real_net),'p05',m(g('p05_adaptive').real_net),'n06_ctl',m(g('n06_ctl_breadth').real_net))
for n_ in('sq_expand','adv_expand','noise_brk','edge_breakout','ch_break','rev_fbreak','orbfade'): q=g(n_); print('17/04',n_,len(q),q.day.nunique(),'real',m(q.real_net),'net',m(q.net),'up10 & lost',(q.peak_bid>=10).sum(),((q.peak_bid>=10)&(q.real_net<=0)).sum())
p=g('p05_adaptive'); print('17 p05',len(p),'held under 5 s',((p.t_out-p.t_in)<5).sum())
L=T[(T.book=='conductor')&(T.day>='2026-11-09')]; src=T[noacc].assign(s=T.t_in.round(0)); key=set(zip(src.day,src.strike,src.rr,src.t_in.round(1),src.t_out.round(1)))
print('18 conductor',len(L),'no exact twin buy+sell',sum((r.day,r.strike,r.rr,round(r.t_in,1),round(r.t_out,1)) not in key for r in L.itertuples()))
# 15/16 ranges
for dd in('2026-11-25','2026-12-01','2026-12-10','2026-12-14','2026-12-18'):
    D=B.day(dd); s_=D.spot[900:3600]; s_=s_[s_>0]; print('15',dd,round(float(s_.min()),1),round(float(s_.max()),1))
# 06 size
def thin(n):
    k_=t_=0
    for r in g(n).itertuples():
        D=B.day(r.day); k=D.ix.get(B.key(r)); i=D.sec(r.t_in)
        if k is None: continue
        q=int(1e5//(r.ask*65))*65; t_+=1; k_+= D.askq[k,i]<q
    return k_,t_
print('06 thin buys',thin('apex_edge'),thin('spot_orb45'))
# 19 L1 on opening-range entries under the premium rules of today is agent's walk; simple count on tape: +10 then +3 before the recorded sale
ch=[]
for r in o[o.day>='2026-10-28'].itertuples():
    D=B.day(r.day); k=D.ix.get(B.key(r)); i,j=D.sec(r.t_in)+1,D.sec(r.t_out); b=D.bid[k,i:j]/r.ask*100-100
    h=np.flatnonzero(b>=10); st=np.flatnonzero(b<=-10); lim=st[0] if len(st) else 10**9
    if len(h):
        z=np.flatnonzero(b[h[0]:]<=3)
        if len(z) and h[0]+z[0]<lim: ch.append((r.day,r.hm if hasattr(r,'hm') else '',round(b[h[0]+z[0]],1),round(r.real_net,1)))
print('19 L1 touches',len(ch),ch)
