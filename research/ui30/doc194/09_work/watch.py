import pickle,sys,statistics as st
from collections import Counter
d=pickle.load(open(sys.argv[1],'rb'))
def pc(x,ps=(5,25,50,75,95,100)):
    x=sorted(x); return [round(x[min(len(x)-1,int(p/100*len(x)))],3) for p in ps] if x else None
for day,rows in d.items():
  for name,sel in (('held',lambda r:r[2]),('flat',lambda r:not r[2])):
    R=[r for r in rows if sel(r) and not r[4] and r[6]]
    S=[r for r in R if 'watch_s' in r[6][1]]
    w=[r[6][1]['watch_s'] for r in S]
    print('\n',day,name,len(R),'with fut',len(S),'watch_s pct',pc(w),'gaps max',max(r[6][1]['gaps'] or 0 for r in S))
    print(' watch==0:',sum(x==0 for x in w),' <60:',sum(x<60 for x in w))
    # resets between successive samples
    n=res=new=0
    for a,b in zip(S,S[1:]):
        if 0<b[0]-a[0]<=(2 if name=='held' else 7):
            n+=1
            if b[6][1]['watch_s']<a[6][1]['watch_s']: res+=1
            if b[6][1]['gaps']<a[6][1]['gaps'] or (b[6][1]['gaps']==0 and b[6][1]['watch_s']<a[6][1]['watch_s']): new+=1
    print(' pairs',n,'restarts',res,'whole ledger wiped',new)
    print(' sup or res tested',sum(1 for r in S if r[6][1]['sup_level'] or r[6][1]['res_level']))
    A=[r for r in rows if sel(r) and not r[4]]
    q=[r[5][1][1]*15 for r in A]; p=[abs(r[5][1][3] or 0) for r in A]
    print(' covered of 15',pc(q),'>=4:',sum(x>=4 for x in q)/len(q),' >6:',sum(x>6 for x in q)/len(q),' |points|',pc(p), 'n',len(A),'pts>4',sum(x>4 for x in p),'q=0',sum(x==0 for x in q))
    print(' premiums tested',Counter(r[6][1].get('premiums_tested') for r in S).most_common(5))
    # sellers
    q=[r for r in A if r[5][2][1]>0]; z=[r for r in q if abs(r[5][2][2])<1e-9]
    print(' SELL n',len(A),'q>0',len(q),'val 0',len(z),round(len(z)/len(q),3))
    V=[r[6][2] for r in R if r[6][2].get('sell_value') is not None]
    c=Counter()
    for v in V:
        m,f,x=v['sell_value_moving'],v['sell_value_fixed'],v['sell_value']
        c['nonzero' if x else 'both zero' if m==0 and f==0 else 'one zero, other not' if m==0 or f==0 else 'opposite signs']+=1
    print(' ',dict(c))
    # OI
    O=[r for r in A if r[5][0][1]>0]
    print(' OI n',len(A),'q>0',len(O),'quality pct',pc([r[5][0][1] for r in O]),'|pts|',pc([abs(r[5][0][3]) for r in O]),'zero',sum(r[5][0][2]==0 for r in O))
    seen={}
    for r in R:
        o=r[6][0]
        if o.get('oi_age_s') is not None and o.get('oi_value') is not None:
            seen.setdefault((o['oi_dc'],o['oi_dp'],o['oi_interval_s']),[]).append(o)
    P=[v[0] for v in seen.values()]
    print('  distinct intervals',len(P),'dc=dp=0:',sum(o['oi_dc']==0 and o['oi_dp']==0 for o in P),'one side 0',sum((o['oi_dc']==0)!=(o['oi_dp']==0) for o in P),
      'confirmed 0:',sum(o['oi_confirmed']==0 for o in P),'none/break/late',Counter(o['oi_marks'] for o in P),
      'residual',sum(bool(o['oi_residual_ce'] or o['oi_residual_pe']) for o in P),'corrob% pct',pc([o['oi_corrob_pct'] or 0 for o in P]),
      'interval',pc([o['oi_interval_s'] for o in P]))
    fl=[(a['oi_lean_ce'],b['oi_lean_ce']) for a,b in zip(P,P[1:])]
    print('  lean flips',sum(x!=y for x,y in fl),'of',len(fl),'cover leg shown',sum(1 for o in P if o['oi_cover_leg']))
    ages=[r[6][0]['oi_age_s'] for r in R if r[6][0].get('oi_age_s') is not None]
    print('  age',pc(ages),'>90s:',sum(x>90 for x in ages)/max(1,len(ages)))
