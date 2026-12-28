from sim import *; from ana_exits import walk,dayp,lohi; from agree_j import judge
rng=np.random.default_rng(5); o=lambda h,m:(h-9)*3600+m*60; allr=[];rows=[];prev=None
for d in Q.E16+Q.L30:
    D=B.day(d); s=pd.Series(D.spot).where(lambda v:v>0).ffill().values; q=s[o(9,15):o(15,30)]; op=q[np.isfinite(q)][0]; rr=lambda a,b:np.nanmax(s[a:b])-np.nanmin(s[a:b]); r45,r30=rr(o(9,15),o(9,45)),rr(o(9,15),o(10,30))
    med=np.median([x['r45'] for x in allr[-10:]]) if len(allr)>=5 else np.nan; medb=np.median([x['r1030'] for x in allr[-10:]]) if len(allr)>=5 else np.nan
    allr.append(dict(day=d,r45=r45,m45=s[o(9,45)]-op,r1030=r30,m1030=s[o(10,30)]-op,med=med,med1030=medb,gap=op-prev if prev else np.nan,rng=np.nanmax(q)-np.nanmin(q),move=q[-1]-op)); prev=q[-1]
G=pd.DataFrame(allr).set_index('day'); G['wide']=G.r45>G.med; G['oneway']=G.m45.abs()/G.r45>=.6; G['wide1030']=G.r1030>G.med1030; G['oneway1030']=G.m1030.abs()/G.r1030>=.6; G['new_ground']=G.r1030>=1.25*G.r45
rules=[]
for ds,L in(('30',Q.L30),('early',Q.E16)):
    X=pd.read_pickle(W+f'X{ds}.pkl').sort_values(['day','i']).reset_index(drop=True); T=pd.read_pickle(W+f'T{ds}.pkl'); T=T[~T.fam.isin(['ACCOUNT','CONTROL'])]
    dte=T.groupby('day').dte.min(); G.loc[L,'dte']=dte.reindex(L); G.loc[L,'exp']=(dte==0).reindex(L)
    fd=X.groupby(['day','fam']).own.mean().unstack().reindex(L); bd=T.groupby(['day','book']).cost.apply(lambda v:((1+v/100).prod()-1)*100).unstack().reindex(L)
    g=G.loc[L].copy(); g['fam_avg']=fd.mean(axis=1); g['books_up']=(bd>0).sum(axis=1)/bd.notna().sum(axis=1); g['book_med']=bd.median(axis=1); g['hold30']=X.groupby('day').E1_30.mean()
    G0=g.copy(); print('=====',ds,'day facts: days with fact yes/no, average family trade %, share of books up; p by shuffling days')
    g=g[g.fam_avg.notna()&g.hold30.notna()&g.med.notna()]
    for f in['wide','oneway','exp','wide1030','oneway1030','new_ground']:
        m=g[f].astype(bool)
        if m.sum() in(0,len(m)): continue
        out=[]
        for c in('fam_avg','books_up','hold30'):
            v=g[c].values; z=v[m].mean()-v[~m].mean(); p=np.mean([abs((lambda k:v[k].mean()-v[~k].mean())(rng.permutation(m.values)))>=abs(z) for _ in range(2000)]); out.append(f"{c} {v[m].mean():+.2f}/{v[~m].mean():+.2f} p {p:.2f}")
        print(f"{f:11} {m.sum()}/{(~m).sum()} "+' | '.join(out))
    if ds=='30':
        # does one day lift most books? compare spread of day averages with shuffled days
        z=((fd-fd.mean())/fd.std()); real=z.mean(axis=1).var(); sh=[pd.concat([pd.Series(rng.permutation(z[c].values)) for c in z],axis=1).mean(axis=1).var() for _ in range(500)]
        print('shared day effect: variance of the day average',round(real,3),'shuffled',round(np.mean(sh),3),'p',np.mean(np.array(sh)>=real))
        P=bd[bd.columns[bd.notna().sum()>=5]]; 
        out=[]
        for d in L:
            f=fd.loc[d].dropna().sort_values(); n=X[X.day==d].fam.value_counts(); f=f[n.reindex(f.index)>=1]; x=G0.loc[d]; t=X[(X.day==d)]
            side=t[sgn(t.rr)==np.sign(x.move)]; k45=('wide' if x.wide else 'narrow')+' first 30 min, '+('one-way ' if x.oneway else 'two-way ')+('up' if x.m45>0 else 'down')
            k1030=('one-way ' if x.oneway1030 else 'two-way ')+('up' if x.m1030>0 else 'down')+(', range still growing' if x.new_ground else ', range not growing')
            why=[]
            if abs(x.move)>=.6*x.rng and x.rng>=300: why.append('steady one-way day, late buyers of the right side paid')
            elif x.rng<250: why.append('small day, moves too short to cover cost')
            elif abs(x.move)<.35*x.rng: why.append('moves reversed, both sides stopped')
            else: why.append('mixed day')
            why.append(f"right-side trades {side.own.mean():+.2f} %, wrong-side {t[sgn(t.rr)!=np.sign(x.move)].own.mean():+.2f} %")
            fault={'2026-11-13':'dead feed 11:30-12:23','2026-11-25':'wrong opening range','2026-12-01':'wrong opening range','2026-12-10':'wrong opening range','2026-12-03':'index guard blind to 15:20','2026-12-24':'power cut 12:33-12:50'}.get(d,'')
            out.append(dict(day=d,days_to_expiry=int(x.dte),gap=round(x.gap,1),known_0945=k45,range_0945=round(x.r45),known_1030=k1030,range_1030=round(x.r1030),day_range=round(x.rng),open_to_close=round(x.move),books_up=int((bd.loc[d]>0).sum()),books=int(bd.loc[d].notna().sum()),median_book_pct=round(x.book_med,1),family_trade_avg=round(x.fam_avg,2),
              best=' '.join(f"{a}({b:+.1f}/{n[a]})" for a,b in f[::-1][:3].items()),worst=' '.join(f"{a}({b:+.1f}/{n[a]})" for a,b in f[:3].items()),why='; '.join(why),fault=fault))
        pd.DataFrame(out).to_csv(W+'days.csv',index=False); print(pd.DataFrame(out)[['day','days_to_expiry','known_0945','known_1030','day_range','open_to_close','books_up','books','median_book_pct','family_trade_avg']].to_string())
        # biggest days by money
    Y=X.copy(); Y['m45']=Y.i>=o(9,45); Y['m30']=Y.i>=o(10,30); gg=G.reindex(Y.day)
    keep={'a_wide':~Y.m45|gg.wide.values.astype(bool),'b_side1030':~Y.m30|(sgn(Y.rr)==np.sign(gg.m1030.values)),'c_expiry':gg.exp.values.astype(bool)}
    for s,k in keep.items():
        k=np.asarray(k); O=[];N=[];C=[]
        for q,x in Y.groupby('fam'):
            a=dayp(walk(x,'own'),L); y=x[k[x.index]]; b=dayp(walk(y,'own'),L) if len(y) else a*0; O.append(a);N.append(b); c=x[~k[x.index]].groupby('day').size().reindex(L).fillna(0)
            if ds=='30': rules+=[dict(idea='D1',setting=s,book='family:'+q,day=d,old_day_pct=round(a[d],3),new_day_pct=round(b[d],3),changed_trades=int(c[d])) for d in L]
        a=pd.concat(O,axis=1).mean(axis=1); b=pd.concat(N,axis=1).mean(axis=1); rd=[]
        for _ in range(20): 
            z=[]
            for q,x in Y.groupby('fam'):
                n=k[x.index].sum(); z.append(dayp(walk(x.loc[np.sort(rng.choice(x.index,n,replace=False))],'own'),L).mean() if n else 0)
            rd.append(np.mean(z))
        print(f"D1 {s}: kept {k.sum()} avg {Y.own[k].mean():+.2f} dropped avg {Y.own[~k].mean():+.2f}, winners dropped {((Y.own>0)&~k).sum()} losers {((Y.own<=0)&~k).sum()} | family day {a.mean():+.2f} -> {b.mean():+.2f}, same number dropped at random {np.mean(rd):+.2f} (best 5% {np.percentile(rd,95):+.2f}) | {judge(a,b,L)}")
pd.DataFrame(rules).to_csv(W+'rules_days.csv',index=False)
