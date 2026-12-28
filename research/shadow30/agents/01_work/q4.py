"""luck of a 30-session stretch, duplicates, fault windows, hand checks"""
from an import *
import bench as B
from q3 import T
def roll(s,n=30): return np.array([s[j:j+n].sum() for j in range(len(s)-n+1)])
x,y=Hh['apex_edge'],Hh['edge_gate_only'];m=x.merge(y,on=['day','i','rr','K'],suffixes=('','_b'));d=(m.cost-m.cost_b).groupby(m.day).sum().reindex(Dh).fillna(0).values;w=roll(d)
print('exit lead on the same buys, any 30 earlier sessions: middle %+.0f, 5-95%% %+.0f to %+.0f, best %+.0f; >=+205 %d of %d, >=+298 %d'%(np.median(w),*np.percentile(w,[5,95]),w.max(),(w>=205).sum(),len(w),(w>=298).sum()))
for b,v in(('apex_edge',3.41),('spot_pb45',-1.95),('edge_gate_only',-.42)):
    z=Hh[b];s=z.groupby('day').cost.sum().reindex(Dh).fillna(0).values;n=z.groupby('day').size().reindex(Dh).fillna(0).values;a=roll(s)/roll(n);print(b,v,'share of 30-session stretches at or above: %.1f %%; with 0.94 added for the rebuild %.1f %%'%((a>=v).mean()*100,(a+.94>=v).mean()*100))
    r=T[(T.book==b)&T.day.isin(Q.L30)];g=r.groupby('day').cost.agg(['sum','size']).values;i=rng.integers(0,len(g),(4000,len(g)));q=g[i,0].sum(1)/g[i,1].sum(1);print('   record avg 90%% range %+.2f to %+.2f; without best 3 days %+.2f; first 15 / last 15 sessions %+.2f / %+.2f'%(*np.percentile(q,[5,95]),(g[:,0].sum()-np.sort(g[:,0])[-3:].sum())/(g[:,1].sum()),r[r.day<=Q.L30[14]].cost.mean(),r[r.day>Q.L30[14]].cost.mean()))
k=['day','rr','strike','t_in','t_out'];S=lambda b:set(map(tuple,T[T.book==b][k].round(0).values))
for a,b in(('spot_pb45_r002','spot_pb45'),('edge_gate_trail','edge_gate_only'),('edge_breakout','edge_bracket_only'),('apex_edge','edge_bracket_only')):
    A,Z=S(a),S(b);print(a,len(A),'in',b,'identical trades',len(A&Z),'same buy',len({q[:4] for q in A}&{q[:4] for q in Z}))
sec=lambda t:(t+19800)%86400
U=lambda h,mi,s=0:h*3600+mi*60+s
F={'13 Nov dead feed':('2026-11-13',U(11,30),U(12,23)),'24 Dec power cut':('2026-12-24',U(12,33,28),U(12,50,33)),'24 Dec feed drop':('2026-12-24',U(14,48,6),U(14,50,31))}
for b in('apex_edge','edge_gate_only','edge_gate_trail','edge_bracket_only','edge_breakout','spot_pb45','spot_pb45_r002'):
    r=T[T.book==b]
    for n,(dd,a,z) in F.items():
        q=r[(r.day==dd)&(sec(r.t_in)<z)&(sec(r.t_out)>a)]
        if len(q): print(b,n,q.cost.round(1).tolist())
    q=r[r.day.isin(['2026-11-25','2026-12-10','2026-12-14'])&(sec(r.t_in)<U(10,30))];print(b,'early buys on 25 Nov, 10 and 14 Dec',q.cost.round(1).tolist())
def show(day,b,hh):
    D=B.day(day)
    for r in T[(T.day==day)&(T.book==b)].itertuples():
        t=pd.to_datetime(r.t_in+19800,unit='s').strftime('%H:%M:%S')
        if not t.startswith(hh): continue
        kk=D.ix[B.key(r)];i,j=D.sec(r.t_in),D.sec(r.t_out);seg=D.bid[kk,i:j+1];p=int(np.nanargmax(seg));print(day,t,b,int(r.strike),r.rr,'ask',D.ask[kk,i].round(2),'best bid',seg[p].round(2),'after %.0f min'%(p/60),'sold bid',D.bid[kk,j].round(2),pd.to_datetime(r.t_out+19800,unit='s').strftime('%H:%M:%S'),'Nifty %.0f -> %.0f'%(D.spot[i],D.spot[j]),'net %+.1f'%r.cost,r.reason[:46],'| bid 10 min later',D.bid[kk,min(j+600,B.N-1)].round(2))
for a in(('2026-11-23','apex_edge','09:27'),('2026-11-23','edge_gate_only','09:27'),('2026-12-11','apex_edge','10:58'),('2026-12-11','spot_pb45','10:58'),('2026-12-17','apex_edge','11:01'),('2026-12-17','edge_gate_only','11:01'),('2026-11-25','apex_edge','09:38'),('2026-11-25','spot_pb45','09:38')): show(*a)
r=T[(T.book=='spot_pb45')&T.day.isin(Q.L30)].nsmallest(3,'cost')
for q in r.itertuples(): show(q.day,'spot_pb45',pd.to_datetime(q.t_in+19800,unit='s').strftime('%H:%M'))
r=T[(T.book=='edge_breakout')&T.day.isin(Q.L30)&(T.cost<0)].nlargest(2,'peak_bid')
for q in r.itertuples(): show(q.day,'edge_breakout',pd.to_datetime(q.t_in+19800,unit='s').strftime('%H:%M'))
