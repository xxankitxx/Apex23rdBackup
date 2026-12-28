import sys; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B, pandas as pd, numpy as np
pd.set_option('display.width',260,'display.max_colwidth',60)
o=pd.read_pickle('spot.pkl'); w=pd.read_pickle('dis.pkl')
def sec(t): h,m,s=map(int,t.split(':')); return h*3600+m*60+s-32400
W={d:[(sec(a),sec(b) if isinstance(b,str) else 24300) for a,b in zip(g.a,g.b)] for d,g in w.groupby('day')}
prem=o[(o.typ=='fill')|(o.kind.isin(['LOCK','EARLY_CUSHION','BREAKEVEN','STALL_LOCK']))|((o.kind.isin(['STOP','TARGET']))&o.typ.eq('retest'))|((o.kind=='STOP')&(o.typ!='retest'))]
prem=prem[prem.s.notna()]
def ins(r):
    t=r.i+int(r.s); return any(a<=t<=b for a,b in W.get(r.day,[]))
q=prem[prem.apply(ins,axis=1)]; print('rules due while index not trusted',len(q),'rows'); 
for r in q.sort_values(['day','time']).itertuples():
    D=B.day(r.day);k=D.ix[r.k];a=r.i+int(r.s); print(r.day,r.time,r.book,r.key,r.kind,'due +%d s'%r.s,'late %.0f'%r.late,'buy',r.entry,'ltp@due %.2f bid %.2f'%(D.ltp[k,a],D.bid[k,a]),'sold',r.out,'%.1f'%r.ret,r.full[:45])
# trades open at all in a spell, live pair
for bk in('apex_edge','spot_orb45'):
    h=o[o.book==bk]; n=h[h.apply(lambda r:any(a<=r.j and b>=r.i and b-a>3 for a,b in W.get(r.day,[])),axis=1)]; print(bk,len(h),'trades, open during a >3 s spell:',len(n)); print(n[['day','time','key','held','reason','ret']].to_string())
print(o[o.book.isin(['apex_edge','spot_orb45','edge_bracket_only'])&o.cls.eq('LATE/MISSED')][['day','time','book','key','kind','s','late','entry','out','ret','full']].to_string())
# adv_expand
x=pd.read_pickle('raw.pkl'); x=x[(x.book=='adv_expand')&x.t_out.notna()&x.day.isin(B.days())]
N=dict(sl=.15,be=.09,gb=.20,keep=.55,hold=5400);E=dict(sl=.15,be=.15,gb=.25,keep=.5,hold=1200)
import collections;C=collections.Counter()
for r in x.itertuples():
    D=B.day(r.day);k=D.ix[r.key];p=E if r.expiry==r.day else N; dl=r.exit_fill_delay_s if r.exit_fill_delay_s==r.exit_fill_delay_s else 0
    i=D.sec(r.t_in);j=D.sec(r.t_out-dl); pk=r.entry;hit=None
    for s in range(0,j-i+60):
        b=D.bid[k,i+s]
        if not b>0: continue
        pk=max(pk,b);g=pk/r.entry-1
        if b<=r.entry*(1-p['sl']):hit='SL'
        elif g>=p['gb'] and b<=r.entry*(1+p['keep']*g):hit='GIVEBACK'
        elif g>=p['be'] and b<=r.entry*1.02:hit='BE'
        elif s>=p['hold'] and g<p['gb']:hit='TIME'
        if hit:break
    rec=r.reason.replace('COUNCIL ',''); late=(j-i)-s if hit else None
    st='trail/other exit first' if hit is None or late<-3 else 'on time' if abs(late)<=3 else 'LATE'
    C[(rec,st)]+=1
    if st=='LATE' or (st.startswith('trail') and rec not in('FWD_TRAIL','TIME') ): print(r.day,pd.Timestamp(r.t_in+19800,unit='s').strftime('%H:%M:%S'),r.key[-8:],r.entry,'peakbid',r.peak_bid,'sold',r.exit,r.ret_pct,rec,'sim',hit,s,'held',j-i)
print(C)
