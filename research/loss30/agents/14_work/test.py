import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30/agents/17_work','D:/ApexOptions/research/loss30']
import lib17 as Z,numpy as np,pandas as pd,json,warnings; warnings.filterwarnings('ignore')
B=Z.B; W='D:/ApexOptions/research/loss30/agents/14_work/'; T=pd.read_pickle(W+'T.pkl'); LIM=json.load(open(W+'lim.json')); T=T.reset_index(drop=True)
DAYS=B.days(); SG=T.rr.map({'CE':1,'PE':-1})
T['z']=T.z*SG*ZS if (ZS:=1) and 0 else T.z*SG    # build multiplied by side; stored value is already trade-aligned, so undo
new={}; 
for d in DAYS:
    D=B.day(d); w=D.spot[900:3601]; h,l=float(np.nanmax(w)),float(np.nanmin(w))
    for x in T[(T.day==d)&(T.book!='random_entry')].itertuples():
        k=D.ix[x.key]; sg=1 if x.rr=='CE' else -1; e=float(D.ltp[k,x.i]); 
        if x.book=='orb_right':
            tg=Z.levels(D,x.i,sg,h,l); T.at[x.Index,'target']=tg if tg else np.nan; T.at[x.Index,'orb_far']=l if sg>0 else h
            dte=(Z.dt.date.fromisoformat(x.key.split('|')[2])-Z.dt.date.fromisoformat(d)).days; T.at[x.Index,'delta']=abs(Z.delta(Z.fwd(D,x.i,x.key.split('|')[2]),float(x.strike),(dte*86400+Z.S(15,30)-x.i)/86400/365,e,x.rr)[0])
            a=Z.orb_walk(D,x.key,x.i,sg,h,l); b=Z.orb_walk(D,x.key,x.i,sg,h,l,entry=x.paid)
        elif x.book=='apex_edge': a=Z.edge_walk(D,x.key,x.i,entry=x.print_price); b=Z.edge_walk(D,x.key,x.i,entry=x.paid)
        else: a=b=(np.nan,0,'','')
        T.at[x.Index,'sim_old']=a[0]; T.at[x.Index,'sim_new']=b[0]; T.at[x.Index,'sim_new_j']=b[1]; T.at[x.Index,'sim_new_why']=b[2]
        P,bd=D.ltp[k],D.bid[k]
        for n in (60,120,180):
            s=x.i+n
            if s<x.j and np.nanmax(bd[x.i+1:s+1])<x.paid and bd[s]<=.96*x.paid: T.at[x.Index,f'cut{n}']=(bd[s+1]/x.paid-1)*100-.3; T.at[x.Index,f'cut{n}_j']=s+1
T['exp_gain']=100*T.delta*(T.target-T.spot).abs()/T.paid
T['need']=.2*T.paid/T.delta/((T.ext-T.spot).abs().clip(lower=1))
T.to_pickle(W+'T2.pkl')
print('orb target/delta known',T[T.book=='orb_right'][['target','delta']].notna().mean().to_dict())
print('sim check apex',np.nanmean(abs(T[T.book=='apex_edge'].sim_old-T[T.book=='apex_edge'].cost)),'orb_right',np.nanmean(abs(T[T.book=='orb_right'].sim_old-T[T.book=='orb_right'].cost)))
RULE=[]
def R(idea,setting,book,mask,**k): RULE.append((idea,setting,book,mask,k))
for b in ('apex_edge','orb_right'):
    R('1 run-up dear','prem60>=%.2f'%LIM['prem60'],b,T.prem60>=LIM['prem60']); R('1 run-up dear','vs_avg10>=%.2f'%LIM['vs_avg10'],b,T.vs_avg10>=LIM['vs_avg10']); R('1 run-up dear','pos10>=0.9',b,T.pos10>=.9)
    R('2 fill dear','slip>=%.2f'%LIM['slip_pct'],b,T.slip_pct>=LIM['slip_pct']); R('2 fill dear','spread>=%.2f'%LIM['spread_pct'],b,T.spread_pct>=LIM['spread_pct'])
    if b=='apex_edge': R('2 fill dear','iv_rise>=%.2f'%LIM['iv_rise'],b,T.iv_rise>=LIM['iv_rise'])
    for c in (1,2,4): R('3 dear for the level',f'>{c}%',b,T.level_dear>c)
    for n in (60,120,180): R('6 never-up cut',f'{n}s',b,T[f'cut{n}'].notna(),cost=f'cut{n}',j=f'cut{n}_j')
    R('7 stop from price paid','one',b,(T.sim_new-T.sim_old).abs()>1e-6,cost='sim_new',base='sim_old',j='sim_new_j')
for c in (5,8,10): R('4 booking level too near',f'<{c}%','orb_right',T.exp_gain<c)
for c in (1.5,2,3): R('5 target out of reach',f'>{c}','apex_edge',T.need>c)
for c in (1.,1.5,2.): R('8 falling knife back',f'z<-{c}','apex_edge',T.z<-c)
def acct(S,cost,end):
    r={}
    for d in DAYS:
        m=1.;free=-1
        for a,z,c in S.get(d,[]):
            if a<free: continue
            free=z; m*=1+c/100
        r[d]=(m-1)*100
    return pd.Series(r)
P=T[T.book.isin(['apex_edge','orb_right'])]
def legs(df,cost,j):
    G={}
    for d,i,z,c,b in sorted(zip(df.day,df.i,df[j] if isinstance(j,str) else j,df[cost] if isinstance(cost,str) else cost,df.book),key=lambda x:(x[0],x[1],x[4])): G.setdefault(d,[]).append((i,z,c))
    return G
rng=np.random.default_rng(3); out=[]; csv=[]; o30=DAYS[-30:]; e16=DAYS[:-30]
for idea,s,b,m,k in RULE:
    x=P[P.book==b]; mm=m.reindex(P.index).fillna(False)&(P.book==b); base=k.get('base'); oldc=P.cost.where(~((P.book==b)&bool(base)),P[base] if base else 0) if base else P.cost
    if 'cost' in k: nc=oldc.where(~mm,P[k['cost']]); nj=P.j.where(~mm,P[k['j']]); N=legs(P.assign(c=nc,jj=nj),'c','jj'); bk=lambda df,c:0
    else: N=legs(P[~mm].assign(c=oldc[~mm]),'c','j')
    a=acct(legs(P.assign(c=oldc),'c','j'),0,0); n=acct(N,0,0); g=n-a
    h=P[mm]; hc=oldc[mm]; hn=P.loc[mm.index[mm],k['cost']] if 'cost' in k else hc*0
    for d in DAYS: csv.append((idea,s,'pair:'+b,d,round(a[d],3),round(n[d],3),int((h.day==d).sum())))
    H30=h.day.isin(o30); g30=g[o30]; odd=g30.iloc[::2].mean(); even=g30.iloc[1::2].mean()
    # random drop, same number, last30, in the account
    pr=np.nan
    if 'cost' not in k and H30.sum()>0:
        I=x[x.day.isin(o30)].index; z=[]
        for _ in range(400):
            dr=set(rng.choice(I,H30.sum(),replace=False)); z.append(acct(legs(P[~P.index.isin(dr)&P.day.isin(o30)],'cost','j'),0,0)[o30].sum())
        pr=float(np.mean(np.array(z)>=n[o30].sum()))
    re=''
    if b=='apex_edge' and 'cost' not in k and idea[0] in '1238':
        r=T[T.book=='random_entry']; rm=m[r.index].fillna(False); re=f"{int(rm.sum())}: {r.cost[rm].mean():.2f} vs {r.cost[~rm].mean():.2f}"
    f=lambda q:f"{int(q.sum())} ({int((hc[q]<=0).sum())}L/{int((hc[q]>0).sum())}W) avg {hc[q].mean():.1f}"+(f"->{hn[q].mean():.1f}" if 'cost' in k else '')
    out.append((idea,s,b,f(H30),h[H30].day.nunique(),round(g30.mean(),2),round(odd,2),round(even,2),round((g30.sum()-g30.max())/29,2),f(~H30),round(g[e16].mean(),2),None if pr!=pr else round(pr,2),re))
O=pd.DataFrame(out,columns='idea setting book changed30 days gain30 odd even wo_best changed16 gain16 p_random random_entry'.split()); pd.set_option('display.width',260,'display.max_colwidth',45); print(O.to_string(index=False)); O.to_csv(W+'rules_summary.csv',index=False)
pd.DataFrame(csv,columns='idea,setting,book,day,old_day_pct,new_day_pct,changed_trades'.split(',')).to_csv(W+'rules.csv',index=False)
a=acct(legs(P,'cost','j'),0,0); print('pair base last30 day',a[o30].mean().round(2),'losing',(a[o30]<0).sum(),'| early',a[e16].mean().round(2)); print('trades taken in pair');
