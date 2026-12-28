from lib import *
import pickle,csv
T=Q.t30(); T['tin']=(pd.to_datetime(T.t_in,unit='s')+pd.Timedelta('5h30min')).dt.strftime('%H:%M:%S'); L=Q.L30
R,_=pickle.load(open('tape2.pkl','rb')); RB,_,used=pickle.load(open('bench2.pkl','rb')); rng=np.random.default_rng(3)
# rules.csv: 30 sessions; ideas 1,5,6,7 live trades, 2,3,4 rebuilt trades, 8 not computable on tape
rows=pickle.load(open('rows_live.pkl','rb'))+pickle.load(open('rows_tape.pkl','rb')); it=Q.daily(T[T.book=='itm_vw']).reindex(L).fillna(0)
for s in (2,3,5): rows+=[('8 ITM-HOLD',s,'itm_vw',d,round(it[d],3),'' if it[d] else 0.0,'' if it[d] else 0) for d in L]
w=csv.writer(open('rules.csv','w',newline='')); w.writerow('idea,setting,book,day,old_day_pct,new_day_pct,changed_trades'.split(',')); w.writerows(rows); print('rules.csv',len(rows),len({(r[0],r[1]) for r in rows}),'settings',{sum(1 for r in rows if (r[0],r[1])==k) for k in {(r[0],r[1]) for r in rows}})
F={k:frame(v) for k,v in RB.items()}; FT={k:frame(v) for k,v in R.items()}; dd=lambda x,ds:(Q.daily(x) if len(x) else pd.Series(dtype=float)).reindex(ds).fillna(0)
P={'1 SQ-FAIL':('sq base',['sq edge-5','sq middle','sq far edge']),'2 SQ-MORE':('sq base',['sq box .8','sq 10-min box','sq day .10%']),'3 FB-MORE':('rv base',['rv 10 min old','rv expiry too','rv yesterday too']),'4 NB-AGAIN':('nb base',['nb again 5','nb again 15','nb again 30']),'5 CH-RENT':('ch base',['ch rent 1.25','ch rent 1.5','ch rent 2.0']),'8 ITM-HOLD':('iv hold 1',['iv hold 2','iv hold 3','iv hold 5'])}
w=csv.writer(open('rules_two_years.csv','w',newline='')); w.writerow('idea,setting,day,old_day_pct,new_day_pct'.split(','))
for i,(b,S) in P.items():
    for s in S:
        a,c=dd(F[b],used),dd(F[s],used); w.writerows((i,s,d,round(a[d],3),round(c[d],3)) for d in used)
def rnd(b,s,fr,ds):
    x,n=fr[b],len(fr[s]); a=dd(x,ds).mean(); g=dd(fr[s],ds).mean()-a; r=[dd(x.sample(n,random_state=k),ds).mean()-a for k in range(150)]; print(f"  {s}: {len(x)}>{n} day gain {g:+.2f}; keep as many at random {np.mean(r):+.2f}, as good or better {np.mean(np.array(r)>=g)*100:.0f} %")
print('5 random control, two years'); [rnd('ch base',s,F,used) for s in P['5 CH-RENT'][1]]
E30={k:v[v.day.isin(Q.E16)] for k,v in FT.items()}; print('early 16'); [rnd('ch base',s,E30,Q.E16) for s in P['5 CH-RENT'][1]]
print('kept vs refused, two years, per trade; rent known at the buy'); 
for n in ('iv hold 1','sq base','ch rent 1.5'):
    d=dd(F[n],used).sort_values(); print(n,'day mean',round(d.mean(),2),'without best 5 days',round(d[:-5].mean(),2),'best 5',d[-5:].round(0).to_dict())
q=pd.Series(pd.to_datetime(F['ch rent 1.5'].day)).dt.to_period('Q').astype(str).values; print(F['ch rent 1.5'].groupby(q).cost.agg(['size','mean']).round(2).T.to_string()); q=pd.Series(pd.to_datetime(F['sq base'].day)).dt.to_period('Q').astype(str).values; print(F['sq base'].groupby(q).cost.agg(['size','mean']).round(2).T.to_string())
# do minute bars see the same sq trades as the tape?
h=n=0
for d in B.days():
    a=[x for x in R['sq base'] if x[0]==d]; m=seq(Mins.fromtape(Tape(d)),sq_sig(Mins.fromtape(Tape(d))),sqx(Tape(d).dte0),M['sq'][Tape(d).dte0]) if d in L[:12] else []
    if d in L[:12]: n+=len(a); h+=sum(any(y[2]==x[2] and abs(y[1]-x[1])<=240 for y in m) for x in a)
print('sq tape trades also found from minute bars (12 days)',h,'of',n)
# ec against noise on the same buys
a=T[T.book=='noise_brk']; b=T[T.book=='ec_noise_brk']; m=b.merge(a,on=['day','rr','strike'],suffixes=('_e','_n')); m=m[(m.t_in_e-m.t_in_n).abs()<=5]; print('ec twin buys',len(m),'ec',m.cost_e.sum().round(1),'noise',m.cost_n.sum().round(1)); print(m[(m.cost_e-m.cost_n).abs()>.3][['day','tin_n','rr','strike','cost_n','cost_e','hold_min_n','hold_min_e']].round(1).to_string()); print('ec only:',b[~b.t_in.isin(m.t_in_e)][['day','tin','rr','strike','cost']].round(1).to_string()); print('noise since 14 Dec not in ec',a[(a.day>='2026-12-14')&~a.t_in.isin(m.t_in_n)][['day','tin','strike','cost']].round(1).to_string())
# rev_fbreak: do losers share something?
x=T[T.book=='rev_fbreak'].copy(); z=[]
for r in x.itertuples():
    D=B.day(r.day); i=D.sec(r.t_in); s=pd.Series(D.spot[900:i+1]).ffill().bfill().values; sg=1 if r.rr=='CE' else -1; z.append((sg*(s[-1]-s[0]),sg*(s[-1]-s[max(0,len(s)-3600)]),np.ptp(s),(i-900)/60))
x[['day_move','hour_move','range','mins']]=z; print(x.groupby(x.cost<=0)[['day_move','hour_move','range','mins','dte','entry']].median().round(0)); print(x.groupby([x.rr,x.cost<=0]).size()); print(x.groupby([pd.cut(x.dte,[0,1,4,9]),x.cost<=0]).size().unstack())
for b,day,t in (('sq_expand','2026-12-11','11:4'),('sq_expand','2026-12-14','13:2'),('rev_fbreak','2026-12-17','10:3'),('adv_expand','2026-12-22',None),('noise_brk','2026-12-17','09:'),('ch_break','2026-12-04',None),('sq_expand','2026-12-07',None),('sq_expand','2026-12-24',None)):
    y=T[(T.book==b)&(T.day==day)]; y=y[y.tin.str.startswith(t)] if t else y.loc[[y.cost.abs().idxmax()]]
    for r in y.itertuples():
        D=B.day(r.day); k=D.ix[B.key(r)]; i,j=D.sec(r.t_in),D.sec(r.t_out); g=D.bid[k,i:j+1]; p=int(np.nanargmax(g)); hh=lambda q:f"{9+q//3600:02d}:{q%3600//60:02d}:{q%60:02d}"; print(f"{b} {day} {hh(i)} {int(r.strike)} {r.rr} ask {D.ask[k,i]:.2f} best bid {g[p]:.2f} at {hh(i+p)} sold {hh(j)} bid {D.bid[k,j]:.2f} net {r.cost:+.1f} | Nifty {D.spot[i]:.1f} > {D.spot[i+p]:.1f} > {D.spot[j]:.1f} | {r.why}")
