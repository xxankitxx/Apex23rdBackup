from g import *
P=['apex_edge','orb_right']; f=lambda s:'%d:%02d:%02d'%((s+33300)//3600,(s+33300)//60%60,(s+33300)%60)
print('orbfade trades'); O=[r for d in ALL for r in L.legs('orbfade',d)]
for r in O: print(r['day'],f(r['a']),f(r['z']),r['rr'],int(r['strike']),'%.1f'%r['cost'],r.get('how'),'peak %.1f'%r['peak_bid'],r.get('reason'))
# blocked signals of the pair and what they made
print('blocked in the pair as one account')
for d in ALL:
    t={(r['book'],r['a']) for r in L.acct(P,[d])['trades']}
    for b in P:
        for r in L.legs(b,d):
            if (r['book'],r['a']) not in t: print(d,b,f(r['a']),f(r['z']),r['rr'],int(r['strike']),'%.1f'%r['cost'])
# orbfade as third account: with and without its best trade; against random_entry sets of the same count (one per day, same days)
Pp=ser(P); of=ser(['orbfade']); rng=np.random.default_rng(4); R=L.legs
g=(2*Pp+of*0)/2
for lab,s in (('pair one',Pp),('pair|orbfade',(Pp+of)/2),('Pullback|Opening|orbfade',(ser(P[:1])+ser(P[1:])+of)/3),('three books one account',ser(P+['orbfade'])),('pair|idle',Pp/2)): 
    x=s[L30]; print('%-26s lost %d day %+.2f odd %+.2f even %+.2f worst %.1f grow x%.2f | without orbfade best day %+.2f'%(lab,(x<=0).sum(),x.mean(),x[::2].mean(),x[1::2].mean(),x.min(),(1+x/100).prod(),x.drop(of[L30].idxmax()).mean()))
rd={d:[r['cost'] for r in L.legs('random_entry',d)] for d in L30}; ds=[d for d in L30 if L.legs('orbfade',d)]; pool=[c for v in rd.values() for c in v]
z=[]
for _ in range(3000):
    o=pd.Series(0.,index=L30)
    for d in ds: o[d]=rng.choice(rd[d] or pool)
    z.append(((Pp[L30]+o)/2).mean())
print('random single buys on the same days as the partner: as good as orbfade %.1f %%'%(100*np.mean(np.array(z)>=((Pp+of)/2)[L30].mean())))
# worst days of the pair, one account
for d in Pp.sort_values().index[:6]: print(d,round(Pp[d],1),[(r['book'],f(r['a']),f(r['z']),r['rr'],int(r['strike']),round(r['cost'],1),r.get('how')) for r in L.acct(P,[d])['trades']],'Leader %.1f'%ser(['c20_9y'],[d])[d])
# time in a trade
for b in P+['c20_9y','orbfade','sq_expand']: print(b,'minutes held a day %.0f'%(sum(r['z']-r['a'] for d in L30 for r in L.legs(b,d))/60/30))
# same contract & same direction at the same time: pair vs Leader
def ov(x,y): 
    s=o=same=0
    for d in L30:
        for r in L.legs(x,d):
            s+=r['z']-r['a']
            for q in L.legs(y,d):
                m=min(r['z'],q['z'])-max(r['a'],q['a'])
                if m>0: o+=m; same+=m*(r['rr']==q['rr'])
    return '%.0f %% of the time the other is also in; same side %.0f %% of that'%(100*o/s,100*same/max(o,1))
for x,y in (('apex_edge','c20_9y'),('orb_right','c20_9y'),('apex_edge','orb_right')): print(x,y,ov(x,y))
