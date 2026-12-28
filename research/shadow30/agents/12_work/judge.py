"""verdict numbers from data/new.pkl; writes rules.csv"""
from lib import *
N=pd.read_pickle(W+'data/new.pkl').dropna(subset=['cost']); R=pd.read_csv(W+'data/real.csv').dropna(subset=['cost']); L30,E16=Q.L30,Q.E16; rng=np.random.default_rng(4)
def dy(x,ds): return daily(x).reindex(ds).fillna(0) if len(x) else pd.Series(0.,index=ds)
rows=[]; tab=[]
for (idea,s),G in N[N.idea.str[0]!='0'].groupby(['idea','set'],sort=False):
    for b,g in G.groupby('book'):
        m30='rebuilt' if b=='NEW_agree' else 'real'
        new=g[(g['mode']==m30)&(g.rnd==0)&g.day.isin(L30)]; old=R[(R.book==b)&R.day.isin(L30)]; o,n=dy(old,L30),dy(new,L30)
        ch=[]
        for d in L30:
            a,c=old[old.day==d],new[new.day==d]
            if idea[0] in '16': k=len(a)-len(c)                      # filter: trades dropped
            else: k=max(len(a),len(c))
            ch.append(k); rows.append((idea,s,b,d,round(o[d],3),round(n[d],3),k))
        z=(n-o).values; odd,even=z[::2].mean(),z[1::2].mean()
        nob=(z.sum()-z.max())/29; ka=set(zip(new.day,new.i)); w=sum((d,i) not in ka for d,i,c in zip(old.day,old.i,old.cost) if c>0) if idea[0] in '1567' else np.nan
        k=rng.integers(0,30,(2000,30)); r90=np.percentile(z[k].mean(1),[5,95])
        # early days: rebuilt book against rebuilt rule
        eb=N[(N['mode']=='rebuilt')&(N.rnd==0)&N.day.isin(E16)&(N.idea.str[0]=='0')&(N.book==('n01_ctl_price_ind' if b=='n01_ctl_price' else b))]
        en=N[(N['mode']=='rebuilt')&(N.rnd==0)&N.day.isin(E16)&(N.idea==idea)&(N.set.astype(str)==str(s))&(N.book==('n01_ctl_price_ind' if b=='n01_ctl_price' else b))]
        e=(dy(en,E16)-dy(eb,E16)).mean()
        # control
        if idea[0] in '16':
            v=[]; per=new.groupby('day').size()
            for _ in range(60):
                x=old.sample(n=len(new),random_state=int(rng.integers(1e9))) if len(new) else old[:0]; v.append((x.cost.mean() if len(x) else 0,(dy(x,L30)-o).mean()))
            ctl_avg,ctl_day=np.mean(v,0); p=np.mean([q[0]>=new.cost.mean() for q in v]) if len(new) else np.nan
        else:
            c=g[(g['mode']==m30)&(g.rnd>0)&g.day.isin(L30)]
            ctl_avg=c.cost.mean(); ctl_day=np.mean([dy(q,L30).mean() for _,q in c.groupby('rnd')]) if len(c) else np.nan; p=np.nan
        tab.append(dict(idea=idea,set=s,book=b,n_old=len(old),n_new=len(new),days=new.day.nunique(),changed=sum(ch),avg_old=old.cost.mean(),avg_new=new.cost.mean(),ctl_avg=ctl_avg,p=p,day_old=o.mean(),day_new=n.mean(),gain=z.mean(),lo=r90[0],hi=r90[1],odd=odd,even=even,nobest=nob,early=e,early_n=len(en),early_avg=en.cost.mean(),winlost=w,newdays_up=int((n>0).sum()),lost_new=int((new.cost<=0).sum())))
pd.DataFrame(rows,columns='idea setting book day old_day_pct new_day_pct changed_trades'.split()).to_csv(W+'rules.csv',index=False)
T=pd.DataFrame(tab).round(2); T.to_csv(W+'data/table.csv',index=False); pd.set_option('display.width',300); 
print(T.drop(columns=['days']).to_string(index=False))
print('own rule re-sold (check of the bench): real cost against re-sold, rebuilt, random')
for b in BK:
    a=N[(N.idea.str[0]=='0')&(N.book==b)]; f=lambda m,r,ds:a[(a['mode']==m)&((a.rnd>0)==bool(r))&a.day.isin(ds)].cost
    print(b,'live',len(R[(R.book==b)&R.day.isin(L30)]),round(R[(R.book==b)&R.day.isin(L30)].cost.mean(),2),*[f'{n} {len(x)} {x.mean():+.2f}' for n,x in(('resold',f('real',0,L30)),('random',f('real',1,L30)),('rebuilt30',f('rebuilt',0,L30)),('rebuilt early',f('rebuilt',0,E16)),('early random',f('rebuilt',1,E16)))])
print('choose on odd, judge on even, and the reverse')
for (i,b),g in T.groupby(['idea','book']):
    x,y=g.loc[g.odd.idxmax()],g.loc[g.even.idxmax()]; print(f"{i} {b}: odd picks {x.set} -> even {x.even:+.2f}; even picks {y.set} -> odd {y.odd:+.2f}")
