"""Attack on the one survivor (A, dearer than at the same Nifty level): bins, time of day, quarters, and the same check on every book's trades."""
import sys,json; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L,numpy as np,pandas as pd
W='D:/ApexOptions/research/loss30/agents/01_work/'; R=pd.read_pickle(W+'real.pkl'); o=[]
for l in open(W+'out_hist.jsonl'):
    j=json.loads(l)
    for b,T in j.get('old',{}).items(): o+=[dict(day=j['day'],book=b,cost=t['net'],minute=t['i']//60,**{k:t.get(k) for k in('dear_lvl','lvl_min')}) for t in T if 'R' in t]
H=pd.DataFrame(o); bins=[-99,-6,-3,-1,0,1,2,3,5,99]; ag=['size',lambda v:round(100*(v<=0).mean()),'mean']
def t(x,by): return x.groupby(by,observed=True).cost.agg(ag).round(2).T.values.tolist()
for b in('apex_edge','edge_bracket_only','spot_pb45'):
    h=H[H.book==b]; r=R[(R.book==b)&(R.ep_type=='SPOT-PULLBACK')]; print(b,'bins',bins); print(' two years',t(h,pd.cut(h.dear_lvl,bins))); print(' 46 days  ',t(r,pd.cut(r.dear_lvl,bins)))
h=H[H.book=='apex_edge'].copy(); h['bad']=h.dear_lvl>0; h['q']=pd.PeriodIndex(h.day,freq='Q').astype(str); h['tm']=pd.cut(h.minute,[0,30,60,120,400])
print(h.groupby(['tm','bad'],observed=True).cost.agg(ag).round(2)); print(h.groupby(['q','bad']).cost.agg(['size','mean']).unstack().round(2))
g=h.groupby('day').apply(lambda x:pd.Series([x.cost[x.bad].sum(),x.bad.sum(),x.cost[~x.bad].sum(),(~x.bad).sum()]),include_groups=False).values; rg=np.random.default_rng(1); m=[]
for _ in range(4000): s=g[rg.integers(0,len(g),len(g))].sum(0); m.append(s[0]/s[1]-s[2]/s[3])
print('refused minus kept, pullbacks only, two years',round(g[:,0].sum()/g[:,1].sum()-g[:,2].sum()/g[:,3].sum(),2),'90% range',np.percentile(m,[5,95]).round(2))
F=L.facts(); U=F.drop_duplicates('trade').copy(); U=U[~U.book.str.startswith(('conductor','trial'))]; v={}
for d,x in U.groupby('day'):
    D=L.B.day(d); sp=pd.Series(D.spot.astype(float)).replace(0,np.nan).ffill().values
    for r in x.itertuples():
        i=D.sec(r.t_in-(r.fill_delay if r.fill_delay==r.fill_delay else 0)); a=max(900,i-2700); s=sp[a:i-179]-sp[i]
        if len(s)<30: continue
        z=np.flatnonzero((s[1:]*s[:-1]<=0)); 
        if not len(z): continue
        P=D.ltp[D.ix[L.B.key(r)]]; c=a+int(z[-1])+1
        if P[c]>0 and P[i]>0: v[r.Index]=((P[i]/P[c]-1)*100,(i-c)/60)
U['pl']=pd.Series({k:x[0] for k,x in v.items()}); print('ALL BOOKS distinct',len(U),'have an earlier visit to the level',U.pl.notna().sum())
rg=np.random.default_rng(1)
for p in('last30','early16'):
    y=U[(U.dte>0)&(U.period==p)&U.pl.notna()]
    for nm,lo in(('dearer than 0',0),('dearer than 2 %',2)):
        q=y.assign(bad=y.pl>lo).groupby(['day','bad']).cost.agg(['sum','size']).unstack(fill_value=0).values; m=[]
        f=lambda s:s[1]/s[3]-s[0]/s[2]
        for _ in range(3000): m.append(f(q[rg.integers(0,len(q),len(q))].sum(0)))
        print('ordinary days, all books',p,nm,'dear minus cheap %.2f'%f(q.sum(0)),np.percentile(m,[5,95]).round(2),'days dear worse',int(sum(r[1]/r[3]<r[0]/r[2] for r in q if r[3] and r[2])),'of',sum(1 for r in q if r[3] and r[2]))
bad={(r.day,round(r.t_in,2)) for r in R[(R.book=='apex_edge')&(R.dear_lvl>0)].itertuples()}
for p,ds in(('last30',L.L30),('early16',L.E16)):
    a=L.acct(['apex_edge','orb_right'],ds); b=L.acct(['apex_edge','orb_right'],ds,pick=lambda t,h:not(t['book']=='apex_edge' and (t['day'],round(t['t_in'],2)) in bad))
    print(p,L.show(a)); print(p,'with check A',L.show(b)); print(L.luck(b['days'],a['days']))
r=pd.read_csv(W+'rules.csv'); print(len(r),r.groupby(['idea','setting','book']).ngroups)
D=[('spot_pb45','index stop is far away, so the option can fall 15 to 50 %','14 dear, none bought above its 10-minute average except 1','none','none',"last night's exits failed over two years",'KEEP'),
('apex_edge','5 of 6: Nifty kept falling through the 50 % level; 1 expiry breakout bought at the top second','17 of 24 dear buys are expiry-day breakouts','gamma/theta gate only, no price check','count check A (dearer than at the same Nifty level)','30 days: 15 refused, 12 losers, +1.8 a day; 16 early: 5 of 6 were winners, -3.9; two years +1.3 a day','KEEP'),
('edge_gate_only','same buys as apex_edge','same buys as apex_edge','gamma/theta gate only','none','not tested apart','KEEP'),
('edge_bracket_only','breakouts that turned back at once','81 of 89 dear buys are expiry-day breakouts','none','none (I fails)','I over 10 %: +1.2 a day, -0.1 without best day','KEEP'),
('edge_breakout','breakout turned back','buys fresh highs by design','gamma/theta gate only','none','not tested','STOP'),
('edge_gate_trail','same buys as edge_gate_only','same','gamma/theta gate only','none','not tested','STOP'),
('spot_pb45_r002','none','6 dear','rule R-002 only','none','not tested','STOP')]
o=[]
for b,ws,wd,ec,bc,ef,vd in D:
    g=R[(R.book==b)&(R.period=='last30')]; o.append((b,len(g),int((g.cost<=0).sum()),int((g.how=='STRAIGHT').sum()),int(g.how.isin(['UP_5','UP_10']).sum()),int((g.dear&(g.cost<=0)).sum()),ws,wd,ec,bc,ef,vd))
pd.DataFrame(o,columns='book,trades,lost,straight,gave_back,dear_lost,why_straight,why_dear,entry_check_today,best_change,effect,verdict'.split(',')).to_csv(W+'books.csv',index=False)
