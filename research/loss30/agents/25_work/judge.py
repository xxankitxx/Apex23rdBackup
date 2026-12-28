from com import *
import glob
rng=np.random.default_rng(4); M=pd.read_csv(W+'moves.csv')
T=pd.concat([pd.read_pickle(W+f't{n}.pkl') for n in range(4)]); print('signals with no contract on the tape',T[T.miss==1].groupby(['rule','X']).size().to_dict()); T=T[T.miss==0]; T['x']=T.x.astype(float)
G=pd.concat([pd.read_pickle(W+f'g{n}.pkl') for n in range(3)])[['day','i','sg','x','best','dte']]; G['exp']=G.dte==0; G=pd.concat([G,pd.read_pickle(W+'pc.pkl')]); G['mn']=G.i//60
Y=pd.concat([pd.read_pickle(f) for f in glob.glob(W+'y[0-9]*.pkl')]); C=pd.concat([pd.read_pickle(f) for f in glob.glob(W+'yc*.pkl')]); C['mn']=C.i; Y['i']=Y.i.astype(int)
Y['mn']=Y.i; T['mn']=(T.i//60).astype(int); half=sorted(Y.day.unique()); half=half[len(half)//2]
def ctl(t,g,rep=1000):
    H={k:(v.i.values,v.x.values) for k,v in g.sort_values('i').groupby(['day','sg'])}
    def later(r):
        z=H.get((r.day,r.sg)); q=z[1][np.searchsorted(z[0],r.i):] if z else []
        return q[rng.integers(0,len(q),rep)] if len(q)>3 else np.full(rep,np.nan)
    g=g.assign(b=g.mn//10); iy={k:v.x.values for k,v in g.groupby(['exp','sg','b'])}
    a=np.array([later(r) for r in t.itertuples()]); b=np.array([iy[(r.exp,r.sg,r.mn//10)][rng.integers(0,len(iy[(r.exp,r.sg,r.mn//10)]),rep)] if (r.exp,r.sg,r.mn//10) in iy else np.full(rep,np.nan) for r in t.itertuples()])
    A=np.nanmean(a,0); Bb=np.nanmean(b,0); m=t.x.mean(); return round(np.mean(A),2),round((A>=m).mean(),3),round(np.mean(Bb),2),round((Bb>=m).mean(),3)
def card(t,g,name):
    if len(t)<3: return dict(where=name,trades=len(t))
    dd=t.groupby('day').x.agg(lambda v:((1+v/100).prod()-1)*100); ds=t.groupby('day').x.sum(); bd=ds.idxmax(); tg=np.where(t.sg==0,15,25); a=ctl(t,g)
    return dict(where=name,trades=len(t),days=len(dd),lost=int((t.x<=0).sum()),lose_days=int((dd<=0).sum()),false=int((t.best<tg).sum()),avg=round(t.x.mean(),2),no_best_day=round(t[t.day!=bd].x.mean(),2),day=round(dd.mean(),2),rnd_day=a[0],p_day=a[1],rnd_min=a[2],p_min=a[3],opp=round(t.opp.astype(float).mean(),2),caught=len({c for z in t.caught.astype(str) for c in z.split()}) if 'caught' in t else None)
rows=[]; rl=[]
for (r,X),t in T.groupby(['rule','X']):
    t=t.sort_values(['day','i']); g=G[(G.sg==0)] if r=='R6' else G[G.sg!=0]; c=C[C.sg==0] if r=='R6' else C[C.sg!=0]; y=Y[(Y.rule==r)&(Y.X==X)]
    for nm,ds in (('last30',L.L30),('odd',L.L30[::2]),('even',L.L30[1::2]),('early16',L.E16)): rows.append(dict(rule=r,X=X,**card(t[t.day.isin(ds)],g[g.day.isin(ds)],nm)))
    rows+= [dict(rule=r,X=X,**card(y,c,'2years')),dict(rule=r,X=X,**card(y[y.day<half],c,'2y first')),dict(rule=r,X=X,**card(y[y.day>=half],c,'2y second'))]
    for d in L.ALL: v=t[t.day==d].x; rl.append(dict(idea=r,setting=X,book='new:'+r,day=d,old_day_pct=0,new_day_pct=round((np.prod(1+v/100)-1)*100,3),changed_trades=len(v)))
    dd=y.groupby('day').x.agg(lambda v:((1+v/100).prod()-1)*100); rl+= [dict(idea=r,setting=X,book='new:'+r+':2years',day=d,old_day_pct=0,new_day_pct=round(v,2),changed_trades=int((y.day==d).sum())) for d,v in dd.items()]
R=pd.DataFrame(rows); pd.DataFrame(rl).to_csv(W+'rules.csv',index=False); R.to_csv(W+'cards.csv',index=False); pd.set_option('display.width',260); T.drop(columns=['miss']).to_csv(W+'newtrades.csv',index=False)
for r,q in R[R['where'].isin(['odd','even'])].groupby('rule'):
    o,e=(q[q['where']==w].set_index('X').avg.astype(float).fillna(-99) for w in('odd','even')); print(r,'chosen odd',o.idxmax(),'-> even',e[o.idxmax()],'| chosen even',e.idxmax(),'-> odd',o[e.idxmax()])
print('random, all seconds: tape',G[G.sg!=0].groupby('exp').x.mean().round(2).to_dict(),'2y',C[C.sg!=0].groupby('exp').x.mean().round(2).to_dict(),'25%+ share tape',(G[G.sg!=0].assign(q=lambda z:z.best>=25).groupby('exp').q.mean()).round(3).to_dict(),'2y',C[C.sg!=0].assign(q=lambda z:z.best>=25).groupby('exp').q.mean().round(3).to_dict())
for (r,X),q in R.groupby(['rule','X']):
    print(r,X); 
    for z in q.to_dict('records'):
        if 'lost' in z and z['lost']==z['lost']: print(f"   {z['where']:9s} tr {z['trades']:4.0f} days {z['days']:3.0f} lost {z['lost']:4.0f} ld {z['lose_days']:3.0f} false {z['false']:4.0f} avg {z['avg']:+6.2f} nobest {z['no_best_day']:+6.2f} day {z['day']:+6.2f} | later {z['rnd_day']:+.2f} p{z['p_day']:.2f} | other day {z['rnd_min']:+.2f} p{z['p_min']:.2f} | opp {z['opp']:+.2f} caught {z['caught']}")
