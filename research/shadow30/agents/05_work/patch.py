s=open('two_ctl.py').read(); a=s.index("    picks=[("); b=s.index("O=pd.DataFrame(out")
new='''    rg=np.random.default_rng(int(day.replace('-','')))
    for s in sig:                       # opposite side after EVERY pullback, with the minutes of the move
        m,d=s['m'],s['d']; q=band(-d,m)
        if q:
            x=sell(opt(q['K'],-d),m+1,-d,s['px'],s['o'],lev(m,-d))
            if x: out.append(('opposite','',day,m,'opp',x[1],x[2],x[0],s['mins'],dte))
    for m in rg.integers(15,329,3):     # three random times, random side; stop and target as wide as half a usual move
        m=int(m); d=1 if rg.random()<.5 else -1; q=band(d,m)
        if q:
            x=sell(opt(q['K'],d),m+1,d,C[m]-d*45,C[m]+d*45,lev(m,d))
            if x: out.append(('random','',day,m,'rnd',x[1],x[2],x[0],int(room(q,m,1.))*100+int(room(q,m,.75))*10,dte))
            for w in range(2):          # the same with the pullback's wide target
                pass
'''
open('two_ctl.py','w').write(s[:a]+new+s[b:]+'''
x=O[O.idea=='opposite']; print('opposite by length of move'); print(x.groupby(pd.cut(x.mins,[0,10,20,30,45])).cost.agg(['size','mean']).round(2).T.to_string()); y=O[O.idea=='random']; print('random',len(y),y.cost.mean().round(2)); print('random: room k1 refuses',(y.mins>=100).sum(),'avg',y.cost[y.mins>=100].mean().round(2),'keeps',y.cost[y.mins<100].mean().round(2)); q=y.mins%100>=10; print('room .75 refuses',q.sum(),y.cost[q].mean().round(2),'keeps',y.cost[~q].mean().round(2))
''')
