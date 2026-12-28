from lib import *
Y=pd.concat([pd.read_pickle(W+f'y{p}.pkl') for p in range(6)]).reset_index(drop=True); Y=Y[Y.day<'2026-10-17'].reset_index(drop=True); DS=sorted(Y.day.unique()); H=len(DS)//2; print('sessions',len(DS),DS[0],DS[-1])
def tj(n,T,m,c='cost',ds=DS,luck=300,pool=None):
    T=T.reset_index(drop=True); m=np.asarray(m,bool); r=judge(T,m,ds,c,luck,pool)
    if r.get('ref',0)>4: r['halves']=tuple(round(T[c][m&(T.day<DS[H] if k==0 else T.day>=DS[H]).to_numpy()].mean()-T[c][~m&(T.day<DS[H] if k==0 else T.day>=DS[H]).to_numpy()].mean(),2) for k in (0,1))
    pr(n,r)
g=lambda b:Y[Y.book==b].sort_values(['day','a']).reset_index(drop=True)
if sys.argv[1]=='AB':
    P=g('apex_edge'); print('pullback',len(P),P.cost.mean().round(2))
    for c in (-1,-1.25,-1.5,-1.75,-2): tj(f'A z<{c}',P,P.z0<c)
    for k in (1,2,3): tj(f'A z read {k}s earlier',P,P[f'z{k}']<-1.5)
    for e in (True,False): t=P[P.exp==e]; tj(f'A expiry={e}',t,t.z0<-1.5)
    for b in ('rnd_br','rnd_leader','R|bracket','edge_gate_only','edge_bracket_only','spot_pb45','edge_breakout','spot_dc12_t12'): t=g(b); tj('A '+b,t,t.z0<-1.5,luck=100)
    O=~P.exp
    for c in (-3,-1,0,1,3): tj(f'B dearer>{c}',P,(P.dl>c)&O,pool=O)
    for b in ('rnd_br','edge_gate_only','edge_bracket_only','spot_pb45'): t=g(b); tj('B >0 '+b,t,(t.dl>0)&~t.exp,luck=100,pool=~t.exp)
    a,b=P.z0<-1.5,(P.dl>0)&O; tj('A or B',P,a|b); tj('A and B',P,a&b); tj('A only',P,a&~b); tj('B only',P,b&~a); print('corr',P[['z0','dl']].corr().iloc[0,1].round(3))
    # pair, and freed book
    q=g('orb_right'); G=g('edge_gate_only')
    def acct(A):
        n=[]; day=None
        for r in A.sort_values(['day','a','pri'])[['day','a','z_','cost']].itertuples(index=False):
            if r[0]!=day: day,fr=r[0],-1
            if r[1]<fr: continue
            n.append(r); fr=r[2]
        T=pd.DataFrame(n); return T,dday(T,DS)
    P['pri']=0; q['pri']=1; t0,x0=acct(pd.concat([P,q]))
    for n,m in (('A',a),('B',b),('A or B',a|b)):
        t1,x1=acct(pd.concat([P[~m],q])); z=x1-x0; print(f'pair {n}: trades {len(t0)}>{len(t1)} lost {(t0.cost<=0).sum()}>{(t1.cost<=0).sum()} losing days {(x0<0).sum()}>{(x1<0).sum()} day {x0.mean():+.2f}>{x1.mean():+.2f} gain {z.mean():+.2f}',ci(z),'halves',z[:H].mean().round(2),z[H:].mean().round(2),'nobest',((z.sum()-z.max())/(len(z)-1)).round(2))
else:
    for b in ('apex_edge','orb_right','leader','spot_dc12_t12','edge_breakout','spot_pb45','rnd_br','rnd_leader'):
        t=g(b); n=t[~t.exp].reset_index(drop=True); x=t[t.exp].reset_index(drop=True); print('\n##',b,len(t),round(t.cost.mean(),2),'ordinary',len(n),round(n.cost.mean(),2),'expiry',len(x),round(x.cost.mean(),2))
        k=dict(luck=100)
        for c in (1,1.4,2,3): tj(f'D ord over180>{c}',n,n.over180>c,**k)
        for c in (1.4,3): tj(f'D exp over180>{c}',x,x.over180>c,**k)
        for c in (1,2): tj(f'D ord over60>{c}',n,n.over60>c,**k)
        for c in (10,20,30): tj(f'F exp avg10>{c}',x,x.avg10>c,**k)
        for c in (15,30): tj(f'F exp up300>{c}',x,x.up300>c,**k)
        tj('G refuse IV not falling (5 min)',t,~(t.div300<0),**k); tj('G ordinary only',n,~(n.div300<0),**k); tj('G refuse IV not falling (1 min)',t,~(t.div60<0),**k)
