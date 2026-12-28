from a import *
import glob
X,F=load(); BK=X[X.kind=='book'].drop(columns=['period']); J=F.drop_duplicates(['trade','book'])[['trade','book','period','t_in']].merge(BK,on='trade'); ODD={d:i%2 for i,d in enumerate(L.ALL)}; rows=[]
r=np.random.default_rng(5)
def day(v): return ((1+v/100).prod()-1)*100
def go(tag,book,j,new,src):
    j=j.assign(nw=new,ch=(new!=j.cost.values)); g=j.sort_values('t_in' if 't_in' in j else 'm').groupby('day'); a=pd.DataFrame(dict(o=g.cost.apply(day),n=g.nw.apply(day),c=g.ch.sum())); z=(a.n-a.o); od=np.array([D.get(d,0) for d in a.index])
    s=[z.values[r.integers(0,len(z),len(z))].mean() for _ in range(2000)]; f=j[j.ch]; k=[]
    for _ in range(400):
        u=j.nw.values.copy(); u=j.cost.values.copy(); u[r.choice(len(u),len(f),False)]=0; k.append(pd.Series(np.log1p(u/100)).groupby(j.day.values).sum().pipe(np.expm1).mean()*100)
    print(f"{tag:46s} {src:7s} {book:20s} trades {len(j)} changed {len(f)} on {(a.c>0).sum()} days, winners {(f.cost>0).sum()} of which 15%+ {(f.cost>=15).sum()}, avg changed {f.cost.mean():+.2f}->{f.nw.mean():+.2f}, others {j[~j.ch].cost.mean():+.2f} | day {a.o.mean():+.2f}->{a.n.mean():+.2f} gain {z.mean():+.2f} [{np.percentile(s,5):+.2f},{np.percentile(s,95):+.2f}] odd {z[od==1].mean():+.2f} even {z[od==0].mean():+.2f} without best day {(z.sum()-z.max())/(len(z)-1):+.2f} random drop day {np.mean(k):+.2f}, as good {np.mean(np.array(k)>=a.n.mean()):.2f} losing days {(a.o<0).sum()}->{(a.n<0).sum()}")
    rows.extend((tag,src,book,d,round(t.o,3),round(t.n,3),int(t.c)) for d,t in a.iterrows())
D=ODD
for b in ('spot_dc12_t12','spot_dc12_t12_first','spot_dc12_t12_nolock'):
    for lo,hi in ((7,15),(10,20),(13,35)):
        for per in ('last30','early16'):
            j=J[(J.book==b)&(J.period==per)]; f=j.avg10>=np.where(j.exp,hi,lo); go(f'9 refuse 12-min break if option {lo}%/{hi}% over avg',b,j,np.where(f,0,j.cost),per)
            if per=='last30' and lo==10:
                for e in (True,False): k=j[j.exp==e]; g=k.avg10>=np.where(k.exp,hi,lo); go('   same, '+('expiry' if e else 'other days'),b,k,np.where(g,0,k.cost),per)
Y=pd.concat([pd.read_pickle(f) for f in glob.glob(W+'fam[0-3].pkl')]); Y=Y[Y.cost.notna()&Y.avg10.notna()]; DD=sorted(Y.day.unique()); D={d:i%2 for i,d in enumerate(DD)}
for lo,hi in ((7,15),(10,20),(13,35)):
    j=Y[Y.book=='spot_dc12_t12']; f=j.avg10>=np.where(j.exp,hi,lo); go(f'9 refuse 12-min break if option {lo}%/{hi}% over avg','spot_dc12_t12',j,np.where(f,0,j.cost),'2 years')
for T in (7,10,13):
    j=Y[(Y.book=='orb_right')&~Y.exp]; f=j.avg10>=T; go(f'10 opening range: buy ONLY if option {T}%+ over avg (reverse)','orb_right',j,np.where(f,j.cost,0),'2 years')
    c=j[f].cost; print('   kept trades',len(c),'avg',round(c.mean(),2),'without best 3',round((c.sum()-c.nlargest(3).sum())/(len(c)-3),2),'days',j[f].day.nunique())
D=ODD; R=pd.read_pickle(W+'late.pkl'); R=R[(R.kind=='book')].set_index('trade')
for b in ('apex_edge','spot_orb45','c20_9y','spot_dc12_t12','t28_gap','fade_switch','p05_adaptive','n01_ctl_price','random_entry','sq_expand'):
    for per in ('last30','early16'):
        j=J[(J.book==b)&(J.period==per)]
        if len(j)<20: continue
        q=j.trade.map(R.gap)>=.5; n=np.where(q&j.trade.map(R.j1).notna(),j.trade.map(R.j1),j.cost); go('11 ask out of line by .5%: buy 1 s later',b,j,n,per)
        n8=np.where(q&j.trade.map(R.n1).notna(),j.trade.map(R.n1),j.cost)
        if per=='last30': go('8 neighbour strike, bought 1 s later',b,j,n8,per)
Z=pd.DataFrame(rows,columns='idea,setting,book,day,old_day_pct,new_day_pct,changed_trades'.split(',')); Z.to_csv(W+'rules_more.csv',index=False); print(len(Z))
