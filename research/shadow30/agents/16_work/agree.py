from sim import *; from ana_exits import walk,dayp,lohi
rng=np.random.default_rng(7); rules=[]
def judge(old,new,L):
    z=(new-old).reindex(L).values; return f"day gain {z.mean():+.2f} {lohi(z)} odd {z[::2].mean():+.2f} even {z[1::2].mean():+.2f} without best day {(z.sum()-z.max())/(len(z)-1):+.2f} better/worse {(z>0).sum()}/{(z<0).sum()}"
for ds,L in(('30',Q.L30),('early',Q.E16)):
    X=pd.read_pickle(W+f'X{ds}.pkl').sort_values(['day','i']).reset_index(drop=True); R=pd.read_pickle(W+f'R{ds}.pkl'); F=pd.read_pickle(W+f'F{ds}.pkl')
    print('=====',ds); print('A1 by number of OTHER families on the same side in the last 5 min: count, own avg, lost share, 30-min hold avg, bracket+20 avg | random entries bracket')
    b=np.minimum(X.agree,6); rb=np.minimum(R.agree,6)
    for v in range(7): m=b==v; print(v,'+' if v==6 else ' ',m.sum(),f"own {X.own[m].mean():+.2f} lost {(X.own[m]<=0).mean():.2f} E1_30 {X.E1_30[m].mean():+.2f} E2_20 {X.E2_20[m].mean():+.2f} days {X.day[m].nunique()} | rnd n{(rb==v).sum()} {R.E2_20[rb==v].mean():+.2f}")
    # shifted-time agreement: rotate every other family's entry times by one random offset per family and day
    sess=(9*60,(15*60+20-540)*60) if False else (960,22800); span=sess[1]-sess[0]
    X['fi']=X.fam.astype('category').cat.codes
    def count(x,shift):
        c=np.zeros(len(x),int); i=x.i.values; rr=x.rr.values
        for q,g in x.groupby('fam'):
            off=rng.integers(900,span-900) if shift else 0
            for s in('CE','PE'):
                t=np.sort((g.i.values[g.rr.values==s]-sess[0]+off)%span+sess[0]) if shift else np.sort(g.i.values[g.rr.values==s]); m=(rr==s)&(x.fam.values!=q)
                c[m]+=(np.searchsorted(t,i[m],'left')>np.searchsorted(t,i[m]-300,'left'))
        return c
    real=np.concatenate([count(g,False) for _,g in X.groupby('day')]); sh=[np.concatenate([count(g,True) for _,g in X.groupby('day')]) for _ in range(40)]
    print('mean number agreeing: real',real.mean().round(2),'shifted',np.mean(sh).round(2))
    for k in(1,2,3):
        m=real>=k; d0=X.own[m].mean()-X.own[~m].mean(); d=[X.own[s>=k].mean()-X.own[s<k].mean() for s in sh]; rd=[]
        olds=[];news=[]; n=0
        for q,x in X.groupby('fam'):
            o=dayp(walk(x,'own'),L); y=x[real[x.index]>=k]; w=dayp(walk(y,'own'),L) if len(y) else o*0; olds.append(o);news.append(w)
            ch=(real[x.index]<k); c=x[ch].groupby('day').size().reindex(L).fillna(0)
            if ds=='30': rules+=[dict(idea='A1',setting=k,book='family:'+q,day=dd,old_day_pct=round(o[dd],3),new_day_pct=round(w[dd],3),changed_trades=int(c[dd])) for dd in L]
            # random drop of the same number inside the family
        rnd=[]
        for _ in range(30):
            z=[]
            for q,x in X.groupby('fam'):
                kk=(real[x.index]>=k).sum(); y=x.loc[np.sort(rng.choice(x.index,kk,replace=False))]; z.append(dayp(walk(y,'own'),L).mean() if kk else 0)
            rnd.append(np.mean(z))
        o=pd.concat(olds,axis=1).mean(axis=1); w=pd.concat(news,axis=1).mean(axis=1)
        print(f"A1 >= {k}: kept {m.sum()} of {len(m)} avg {X.own[m].mean():+.2f}, dropped avg {X.own[~m].mean():+.2f} (winners dropped {((X.own>0)&~m).sum()}, losers {((X.own<=0)&~m).sum()}) gap {d0:+.2f}, shifted gap {np.mean(d):+.2f} p {np.mean(np.array(d)>=d0):.2f} | mean family day {o.mean():+.2f} -> {w.mean():+.2f}, random drop of same number {np.mean(rnd):+.2f} (best 5% {np.percentile(rnd,95):+.2f}) | {judge(o,w,L)}")
        fg=X.assign(m=m).groupby('fam').apply(lambda g:pd.Series(dict(n=g.m.sum(),gap=g.own[g.m].mean()-g.own[~g.m].mean()))); print('    families where agreeing trades were better:',(fg.gap>0).sum(),'of',fg.gap.notna().sum())
    # A2 agreement book (days outermost: loading a day is the slow part)
    TR={(k,z):[] for k in(3,4,5) for z in range(4)}
    for d,g0 in X.groupby('day'):
        D=B.day(d); PC={}
        for z in range(4):
            g=g0.copy()
            if z: g['i']=g.groupby('fam').i.transform(lambda v:(v-sess[0]+rng.integers(900,span-900))%span+sess[0])
            g=g.sort_values('i'); i=g.i.values; rr=g.rr.values; fa=g.fi.values; AZ=[]
            for n in range(len(g)):
                w=slice(np.searchsorted(i,i[n]-300,'right'),np.searchsorted(i,i[n],'right')); same=rr[w]==rr[n]; AZ.append(len(set(fa[w][same]))-len(set(fa[w][~same])))
            for k in(3,4,5):
                free=0
                for n in range(len(g)):
                    if AZ[n]<k or i[n]<free or i[n]>END-1800: continue
                    sg=1 if rr[n]=='CE' else -1; kk=pick(D,i[n]+1,sg)
                    if kk is None: continue
                    e=D.ask[kk,i[n]+1]; p=PC.setdefault(kk,None) if False else PC.get(kk)
                    if p is None: p=PC[kk]=P(D,kk)
                    q=p[i[n]+2:i[n]+1802]; hit=(q>=e*1.2)|(q<=e*.9); j=i[n]+2+(int(hit.argmax()) if hit.any() else len(q)-1)
                    TR[(k,z)].append((d,i[n],sg,net(p,j,e))); free=j+1
    for k in(3,4,5):
        t,*s=[pd.DataFrame(TR[(k,z)],columns=['day','i','sg','v']) for z in range(4)]; dd=dayp(t,L)
        if ds=='30': t.to_pickle(W+f'A2_{k}.pkl')
        print(f"A2 {k} net families: {len(t)} trades on {t.day.nunique()} days, lost {(t.v<=0).sum()}, avg {t.v.mean():+.2f}, without best 2 {(t.v.sum()-t.v.nlargest(2).sum())/max(1,len(t)-2):+.2f} | shifted: n {np.mean([len(x) for x in s]):.0f} avg {np.mean([x.v.mean() for x in s]):+.2f} | {judge(dd*0,dd,L)}",flush=True)
        if ds=='30':
            c=t.groupby('day').size().reindex(L).fillna(0); rules+=[dict(idea='A2',setting=k,book='new:agree',day=x,old_day_pct=0,new_day_pct=round(dd[x],3),changed_trades=int(c[x])) for x in L]
pd.DataFrame(rules).to_csv(W+'rules_agree.csv',index=False)
