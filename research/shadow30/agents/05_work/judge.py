from simx import *
p,r=pd.read_csv('prun.csv'),pd.read_csv('rrun.csv'); p['setting']=p.setting.fillna('').astype(str); r['setting']=r.setting.fillna('').astype(str)
norm=lambda s:s.replace('.0','') if s in('1.0','2.0','4.0') else s
p['setting']=p.setting.map(norm); r['setting']=r.setting.map(norm); L=[d for d in Q.L30]; E=[d for d in Q.E16 if d>='2026-10-29']
G=lambda t,i,s:t[(t.idea==i)&(t.setting==s)]
pb,rb=G(p,'base',''),G(r,'base',''); opp=lambda s:pd.concat([G(p,'1 slow','20'),G(p,'8 opposite',s).query("side=='opp'")])
R=[]
for s in('10','20','30'): R.append(('1 slow',s+' min',G(p,'1 slow',s),rb))
for s in('0.75','1','1.25'): R.append(('2 room','k '+s,G(p,'2 room',s),G(r,'2 room',s)))
for s in('1','2','4'): R.append(('3 not at high',s+' %',pb,G(r,'3 not at high',s)))
for s in('0.46','nearest','one in'): R.append(('4 strike normal days',s,G(p,'4 strike',s),rb))
for s in('lag','nearest','two in'): R.append(('5 strike expiry',s,pb,G(r,'5 lag strike',s)))
R+=[('6 two together','slow20+room1',G(p,'6 two','slow20+room1'),G(r,'2 room','1')),('6 two together','slow20+high2',G(p,'1 slow','20'),G(r,'3 not at high','2')),('6 two together','room1+high2',G(p,'2 room','1'),G(r,'6 two','room1+high2'))]
for w in('2','5','10'): R.append(('7 ask again',w+' min',G(p,'7 ask again',f'room {w}m'),G(r,'7 ask again',f'high {w}m')))
for s in('structure','t28 exits'): R.append(('8 opposite side of a spike',s,opp(s),rb))
base=pd.concat([pb,rb]); C=lambda x:x.assign(t_in=x.i,peak_bid=x.peak)
rows=[]; day=lambda t:Q.daily(C(t)).round(3)
key=lambda t:set(zip(t.setup,t.i,t.cost))
print('BASE rebuilt L30',Q.card(C(base[base.day.isin(L)])))
for idea,s,a,b in R:
    n=pd.concat([a,b]); O=day(base).reindex(Q.DAYS).fillna(0); N=day(n).reindex(Q.DAYS).fillna(0); ch={d:len(key(base[base.day==d])^key(n[n.day==d])) for d in L+E}
    ch={d:(len(key(base[base.day==d])-key(n[n.day==d]))+len(key(n[n.day==d])-key(base[base.day==d]))) for d in L+E}
    rows+=[(idea,s,'t28_gap',d,O[d],N[d],ch[d]) for d in L]
    z=lambda ds:base[base.day.isin(ds)]; y=lambda ds:n[n.day.isin(ds)]
    df=np.array([N[d]-O[d] for d in L]); J2=Q.judge(C(z(L)),C(y(L))); de=np.mean([N[d]-O[d] for d in E])
    gone=[t for t in z(L).itertuples() if (t.setup,t.i,t.cost) not in key(y(L))]; new=[t for t in y(L).itertuples() if (t.setup,t.i,t.cost) not in key(z(L))]
    f=lambda q:f"{len(q)} ({sum(t.cost>0 for t in q)} won, avg {np.mean([t.cost for t in q]) if q else 0:+.1f})"
    print(f"{idea:26} {s:13} L30 day {df.mean():+5.2f} [{J2['range90'][0]:+.2f},{J2['range90'][1]:+.2f}] odd {df[::2].mean():+5.2f} even {df[1::2].mean():+5.2f} w/o best {(df.sum()-df.max())/29:+5.2f} early {de:+5.2f} | trades {J2['old']['trades']}->{J2['new']['trades']} avg {J2['old']['avg']:+.2f}->{J2['new']['avg']:+.2f} lost days {J2['old']['losing_days']}->{J2['new']['losing_days']} | out {f(gone)} in {f(new)} chg days {sum(1 for d in L if ch[d])}")
pd.DataFrame(rows,columns='idea setting book day old_day_pct new_day_pct changed_trades'.split()).to_csv('rules.csv',index=False)
# filters against dropping the same number at random
rng=np.random.default_rng(2)
def rd(n,b,k,ds):
    b,k=b[b.day.isin(ds)],k[k.day.isin(ds)]; m=~b.setup.isin(k.setup); c=b.cost.values; q=m.sum()
    if q==0: return
    u=np.array([c[rng.permutation(len(c))[:q]].mean() for _ in range(4000)]); print(f"{n:22} refused {q}/{len(c)} lost {(b.cost[m]<=0).sum()} winners lost {(b.cost[m]>0).sum()} refused avg {b.cost[m].mean():+.2f} kept avg {b.cost[~m].mean():+.2f} | random drop at least as good {(u<=b.cost[m].mean()).mean():.2f}")
for nm,ds in(('L30',L),('early',E)):
    for s in('10','20','30'): rd(f'{nm} slow {s}',pb,G(p,'1 slow',s),ds)
    for s in('0.75','1','1.25'): rd(f'{nm} room {s} normal',pb,G(p,'2 room',s),ds)
# strike, same setups
w=p[p.idea.isin(['base','4 strike'])].assign(n=lambda x:x.setting.replace('','band')).pivot_table(index=['day','setup'],columns='n',values='cost').dropna().reset_index()
for nm,ds in(('L30',L),('early',E)): z=w[w.day.isin(ds)]; print(nm,'same setups',len(z),z[['0.46','nearest','band','one in']].mean().round(2).to_dict())
