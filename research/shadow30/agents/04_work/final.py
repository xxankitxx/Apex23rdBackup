import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
from rep import *
rows=[]; day0=lambda s:s.reindex(Q.L30).fillna(0)
def add(idea,setting,book,old,new,ch): 
    for d in Q.L30: rows.append((idea,setting,book,d,round(old[d],3),round(new[d],3),int(ch.get(d,0))))
for b,bk in(('RG','spot_dual_rg'),('LT','lvl_trail')):
    x=X[X.day.isin(Q.L30)&X.books.str.split().apply(lambda v:bk in v)]
    for s in 'A1 A2 A3 B15 B25 B40 D3 D6 D9 E16 E20 E30 G'.split():
        o=f'{b}:'+('none' if s[0]=='A' else 'A1'); n=f'{b}:{s}'; ch=((x[o]-x[n]).abs()>.01).groupby(x.day).sum()
        add(s[0],s,('spot_dual_lvl' if b=='RG' else 'lvl_trail') if s[0]!='A' else bk,day0(day(x,o)),day0(day(x,n)),ch)
C=pd.read_pickle(W+'c.pkl')
for bk in('spot_dual_lvl','lvl_trail'):
    o=C[(C.book==bk)&(C['T']=='0')]
    for T in('10','20','30'):
        n=C[(C.book==bk)&(C['T']==T)]; ks=lambda q:q[q.why=='own'].groupby('day').size(); ad=n[n.why!='own'].groupby('day').size(); dr=ks(o).sub(ks(n),fill_value=0)
        add('C','C'+T,bk,day0(Q.daily(o)),day0(Q.daily(n)),ad.add(dr,fill_value=0))
T=Q.t30(); f=lambda b:T[T.book==b]; du=f('spot_dual')
for nm in('F1','F2','F3'):
    n=pd.read_pickle(W+nm+'.pkl'); k=lambda q:q.day+q.rr+q.strike.astype(str)+q.t_in.round().astype(int).astype(str); a,b=k(du),k(n); ch=du[~a.isin(set(b))].groupby('day').size().add(n[~b.isin(set(a))].groupby('day').size(),fill_value=0); add('F',nm,'spot_dual',day0(Q.daily(du)),day0(Q.daily(n)),ch)
for a,b in [('spot_dual','spot_dual_rg'),('spot_dual_rg','spot_dual_lvl'),('spot_dual_lvl','lvl_trail'),('lvl_trail','lvl_trail_re'),('lvl_trail_re','lvl_trail_rx'),('lvl_trail_rx','lvl_trail_rx_c10'),('lvl_trail','lvl_trail_be'),('lvl_trail_rx','lvl_trail_rx_be')]:
    x,y=f(a),f(b); k=lambda q:q.day+q.rr+q.strike.astype(str)+(q.t_in/3).round().astype(int).astype(str)+'_'+(q.t_out/3).round().astype(int).astype(str); u,v=k(x),k(y); ch=x[~u.isin(set(v))].groupby('day').size().combine(y[~v.isin(set(u))].groupby('day').size(),max,fill_value=0)
    add('H' if '_r' in b[9:] and 'be' not in b else 'T','book as built: '+b,a,day0(Q.daily(x)),day0(Q.daily(y)),ch)
pd.DataFrame(rows,columns='idea,setting,book,day,old_day_pct,new_day_pct,changed_trades'.split(',')).to_csv(W+'rules.csv',index=False); print(len(rows),len(rows)/30)
# faults
print(T[T.book.isin(['spot_dual_lvl','lvl_trail'])&T.reason.str.contains('BOOK at OR')&T.day.isin(['2026-11-25','2026-12-01','2026-12-10'])][['day','book','t_in','rr','strike','cost','reason']].to_string())
BKS='spot_dual spot_dual_rg spot_dual_lvl lvl_trail lvl_trail_re lvl_trail_rx lvl_trail_rx_c10 lvl_trail_rx_be lvl_trail_be'.split()
import datetime as dt
def sec(d,h,m): return dt.datetime.fromisoformat(f'{d}T{h:02}:{m:02}:00+05:30').timestamp()
for d,a,b in(('2026-11-13',(11,30),(12,23)),('2026-12-24',(12,33),(12,50))):
    q=T[T.book.isin(BKS)&(T.day==d)&(T.t_in<sec(d,*b))&(T.t_out>sec(d,*a))]; print('held through fault',d,q[['book','cost','reason']].to_string())
for b in BKS:
    x=f(b); g=(x.cost+.3+x.spread_pct); up=x.peak_bid; los=x[x.cost<=0]; dd=Q.daily(x)
    print(b,'before costs %.2f'%g.mean(),'losers',len(los),'never +3:',int((los.peak_bid<3).sum()),'was +10:',int((los.peak_bid>=10).sum()),'expiry n %d avg %.2f | other n %d avg %.2f'%((x.dte==0).sum(),x.cost[x.dte==0].mean(),(x.dte>0).sum(),x.cost[x.dte>0].mean()),'best2 sum %.0f of %.0f; best day %.0f %s'%(x.cost.nlargest(2).sum(),x.cost.sum(),dd.max(),dd.idxmax()),'sum odd %.0f even %.0f'%(x[x.day.isin(Q.L30[::2])].cost.sum(),x[x.day.isin(Q.L30[1::2])].cost.sum()))
