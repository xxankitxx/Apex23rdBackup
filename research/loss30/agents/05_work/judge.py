import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L,pandas as pd,numpy as np
W='D:/ApexOptions/research/loss30/agents/05_work/'; V=pd.read_pickle(W+'V.pkl'); G=pd.read_pickle(W+'G2.pkl'); rng=np.random.default_rng(4)
G=G.merge(V.drop(columns=['day','kind','cost']),on='trade'); print(G.groupby('kind').apply(lambda q:pd.Series(dict(n=len(q),real=q.cost.mean(),rebuilt=q.re.mean(),corr=q.cost.corr(q.re),lag=q.lag.mean(),gate=q.gate.median()))).round(2).to_string())
DS=[d for d in L.ALL if d>='2026-10-29']; DI={d:i for i,d in enumerate(DS)}; IDX=rng.integers(0,30,(1000,30))
D=lambda x,c:pd.Series(100*np.expm1(np.bincount(x.day.map(DI).values,np.log1p(x[c].values/100),len(DS))),DS)
rows=[]; out=[]
KS=dict(all=None,pullback=['pullback'],expiry=['expiry'],filler=['filler'])
def ev(idea,s,book,x,old,new,sel,ks):   # x trades with columns; new nan = not bought
    x=x.copy(); x['o']=old; x['n']=new; x['n']=x.n.fillna(0.); x=x[x.o.notna()]; ch=sel.reindex(x.index).fillna(False)
    ds=DS; a=D(x,'o'); b=D(x,'n'); z=b-a; l3=[d for d in ds if d in L.L30]; e=[d for d in ds if d not in L.L30]; zz=z[l3]
    q=zz.values[IDX].mean(1); y=x[x.period=='last30']; c=ch[y.index]; ye=x[x.period!='last30']; ce=ch[ye.index]
    if not ks: 
        n=x[ch].groupby('day').size()
        for d in ds: out.append((idea,s,book,d,round(a[d],3),round(b[d],3),int(n.get(d,0))))
    r=dict(idea=idea,set=s,book=book,kind=ks or 'all',chg=int(c.sum()),chdays=y[c].day.nunique(),old=y.o[c].mean(),new=y.n[c].mean(),winlost=int(((y.o>0)&(y.n<=0)).sum()),lossgone=int(((y.o<=0)&((y.n>=0))).sum()),day=zz.mean(),lo=np.percentile(q,5),hi=np.percentile(q,95),odd=zz.values[::2].mean(),even=zz.values[1::2].mean(),nobest=(zz.sum()-zz.max())/(len(zz)-1),early=z[e].mean(),e_chg=int(ce.sum()),e_old=ye.o[ce].mean(),kept=y.o[~c].mean())
    if idea[0] in '14':       # random drop within kind
        v=y.o.values; kd=y.kind.values; m=np.zeros(500)
        for kk in set(kd):
            p=v[kd==kk]; nn=int((c.values&(kd==kk)).sum())
            if nn: m+=p[np.argpartition(rng.random((500,len(p))),nn-1,axis=1)[:,:nn]].sum(1)
        r['rand']=(m<=y.o[c].sum()).mean()
    rows.append(r)
for book,x in G.groupby('book'):
    for kn,kk in KS.items():
        if kk and (book not in('t28_gap','t28_all') or (book=='t28_all' and kn!='filler') or (book=='t28_gap' and kn=='filler')): continue
        z=x if not kk else x[x.kind.isin(kk)]; k='' if not kk else kn
        if not len(z): continue
        for q in (.5,1,2): s=z.lag<-q; ev('1 fair price',q,book,z,z.cost,z.cost.where(~s),s,k)
        for q in (.35,.5,.7): s=z.gate<q; ev('4 decay',q,book,z,z.cost,z.cost.where(~s),s,k)
        for q in (4,6,8): s=z[f'cut{q}'].notna(); ev('7 never up',q,book,z,z.cost,z[f'cut{q}'].where(s,z.cost),s,k)
        if book=='random_entry': continue
        if kn in('all','pullback'):
            for q in (3,6,10): s=z.kind=='pullback'; ev('2 turn first',q,book,z,z.re,z[f'turn{q}'].where(s,z.re),s,k)
        if kn!='pullback':
            for q in (5,15,30): s=z.kind!='pullback'; ev('3 hold first',q,book,z,z.re,z[f'hold{q}'].where(s,z.re),s,k)
            for q in (4,6,8): s=z[f'lost{q}'].notna(); ev('5 level lost',q,book,z,z.cost,z[f'lost{q}'].where(s,z.cost),s,k)
        # 6 added
        z2=z.sort_values('t_in').copy(); z2['nx']=z2.groupby('day').i.shift(-1); hs=z2.reason.str.contains('premium')
        for q in (10,20,30):
            s=hs&(z2.again_w<=q)&((z2.again_i<z2.nx)|z2.nx.isna()); z2['new']=np.where(s,((1+z2.cost/100)*(1+z2.again.fillna(0)/100)-1)*100,z2.cost)
            ev('6 buy again',q,book,z2,z2.cost,z2.new,s,k); rows[-1]['added_avg']=z2.again[s&(z2.period=='last30')].mean(); rows[-1]['e_added']=z2.again[s&(z2.period!='last30')].mean(); rows[-1]['added_lost']=(z2.again[s&(z2.period=='last30')]<=0).sum()
T=pd.DataFrame(rows).round(2); T.to_csv(W+'judge.csv',index=False); pd.DataFrame(out,columns='idea,setting,book,day,old_day_pct,new_day_pct,changed_trades'.split(',')).to_csv(W+'rules_t.csv',index=False)
pd.set_option('display.width',300,'display.max_columns',60,'display.max_rows',500)
print(T[(T.kind!='all')|T.book.isin(['random_entry'])].drop(columns=['added_lost']).sort_values(['idea','kind','set']).to_string(index=False)); print(T[(T.kind=='all')&(T.book!='random_entry')].groupby(['idea','set'])[['chg','day','odd','even','nobest','early','winlost','lossgone','rand']].mean().round(2).to_string())
# holds by selection check: turn/hold: price paid later vs kept trades at old price
for k,cs in (('pullback',['turn3','turn6','turn10']),('expiry',['hold5','hold15','hold30']),('filler',['hold5','hold15','hold30'])):
    z=G[(G.kind==k)&(G.period=='last30')&(G.book==('t28_all' if k=='filler' else 't28_gap'))]
    for c in cs: m=z[c].notna(); print(k,c,'kept',m.sum(),'old price',z.re[m].mean().round(2),'new price',z[c][m].mean().round(2),'| not bought',(~m).sum(),'avg',z.re[~m].mean().round(2),'winners',(z.re[~m]>0).sum())
