"""Ideas 1 to 8 on distinct real trades, random buys as control. Odd days choose or train, even days judge, and the reverse; then trained on 30 days, judged on early16."""
import sys, glob, numpy as np, pandas as pd, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L
from sklearn.ensemble import HistGradientBoostingClassifier as HC, HistGradientBoostingRegressor as HR
from sklearn.metrics import roc_auc_score as auc
W='D:/ApexOptions/research/loss30/agents/16_work/'; E=pd.concat([pd.read_pickle(f) for f in sorted(glob.glob(W+'ev_*.pkl'))]).reset_index(drop=True); F=L.facts(); U=F.drop_duplicates('trade').set_index('trade')
E['exp']=(E.expiry==E.day).astype(int); E['ce']=(E.rr=='CE').astype(int)
for nm in ('sp','fu','iv','ot'): E[f'b_{nm}60']=-E[f'{nm}-60']; E[f'b_{nm}30']=-E[f'{nm}-30']
idx={d:i for i,d in enumerate(L.ALL)}; E['di']=E.day.map(idx); E['per']=np.where(E.day.isin(L.L30),np.where((E.di-idx[L.L30[0]])%2==0,'odd','even'),'early')
R=E[E.rnd==0].copy(); R['cost']=U.cost.reindex(R.trade).values; R['how']=U.how.reindex(R.trade).values; R['hold']=(U.t_out-U.t_in).reindex(R.trade).values; R['straight']=(R.how=='STRAIGHT')
Q=E[E.rnd.isin([1,4])].copy(); Q['cost']=Q.c1; Q['hold']=Q.e1; Q['straight']=(Q.c1<=0)&(Q.p1<1)
C1=R.copy(); C1['cost']=R.c1; C1['hold']=R.e1; C1['straight']=(R.c1<=0)&(R.p1<1)
fc=[c for c in E.columns if c.startswith('b_')]+['iv0','basis','fwdlead','exp','ce']; FOLDS=(('odd','even'),('even','odd'),('odd+even','early'))
par=dict(max_depth=3,learning_rate=.05,max_iter=150,min_samples_leaf=150,l2_regularization=5,random_state=0); rows=[]; tab=[]; rng=np.random.default_rng(3)
def boot(day,x):
    g=pd.DataFrame(dict(d=day,x=x)).groupby('d').x.agg(['sum','size']).values; i=rng.integers(0,len(g),(1500,len(g))); m=g[i,0].sum(1)/g[i,1].sum(1); return np.percentile(m,5),np.percentile(m,95)
def report(idea,setting,g,new,chg,pool,ctl=''):     # refusal: new=nan
    ref=np.isnan(new[chg]).all() if chg.any() else False; old=g.cost.values
    for per in ('odd','even','early'):
        for x in ('all','exp','oth'):
            m=(g.per==per).values&((g.exp.values==1) if x=='exp' else (g.exp.values==0) if x=='oth' else True); c=m&chg
            if c.sum()<5: continue
            diff=(-old if ref else new-old); av=pool&m; dz=diff-pd.Series(np.where(av,diff,np.nan)).groupby(g.day.values).transform('mean').values   # against cutting or refusing anyone the same day
            z=pd.Series(diff[c]).groupby(g.day.values[c]).sum(); lo,hi=boot(g.day.values[c],dz[c])
            tab.append(dict(idea=idea,setting=setting,who=ctl or 'real',per=per,days=x,trades=int(m.sum()),changed=int(c.sum()),chg_days=len(z),was_avg=old[c].mean(),gain=diff[c].mean(),over_random=dz[c].mean(),lo=lo,hi=hi,
                gain_wo_best_day=(z.sum()-z.max())/c.sum(),losers=int((old[c]<=0).sum()),better=int((diff[c]>0).sum()),winners_lost=int(((old[c]>0)&((new[c]<=0)|np.isnan(new[c]))).sum()),straight=100*g.straight.values[c].mean()))
    if ctl=='':
        for d,ix in g.groupby('day').indices.items():
            n=new[ix]; n=np.where(chg[ix],n,old[ix]); rows.append((idea,setting,'ALL_DISTINCT(avg per trade)',d,round(old[ix].mean(),3),round(np.nanmean(n) if np.isfinite(n).any() else 0,3),int(chg[ix].sum())))
        for b in ('apex_edge','spot_orb45','c20_9y','random_entry'):
            f=F[F.book==b].sort_values('t_in'); mp=pd.Series(np.where(chg,new,old),index=g.trade.values); cm=pd.Series(chg,index=g.trade.values); f=f[f.trade.isin(mp.index)]; f=f.assign(n=mp[f.trade].values,c=cm[f.trade].values)
            for d,q in f.groupby('day'): rows.append((idea,setting,b,d,round((np.prod(1+q.cost/100)-1)*100,3),round((np.prod(1+q.n.dropna()/100)-1)*100,3),int(q.c.sum())))
def tr(g,p): return g[g.per.isin(p.split('+'))]
# 1 learned refusal
S={}; print('AUC (0.50 = knows nothing)')
for a,b in FOLDS:
    A,B=tr(R,a),tr(R,b); m=HC(**par).fit(A[fc],A.straight); s=m.predict_proba(B[fc])[:,1]; ml=HC(**par).fit(A[fc],A.cost<=0); mv=HC(**par).fit(A[['b_vol','b_rng10','iv0','b_px','b_min','exp']],A.straight); mr=HR(**par).fit(A[fc],A.cost.clip(-30,40))
    A1,B1=tr(C1,a),tr(C1,b); mc=HC(**par).fit(A1[fc],A1.straight); s1=mc.predict_proba(B1[fc])[:,1]; Q1=tr(Q,b); sq=mc.predict_proba(Q1[fc])[:,1]; pr=mr.predict(B[fc])
    print(f'{a}->{b}: straight {auc(B.straight,s):.3f}, volatility and time only {auc(B.straight,mv.predict_proba(B[mv.feature_names_in_])[:,1]):.3f}, lost at all {auc(B.cost<=0,ml.predict_proba(B[fc])[:,1]):.3f}, plain exit straight {auc(B1.straight,s1):.3f}, random buys {auc(Q1.straight,sq):.3f}; predicted v real result r={np.corrcoef(pr,B.cost)[0,1]:+.3f}')
    d=pd.DataFrame(dict(q=pd.qcut(s,5,labels=False),st=B.straight.values,c=B.cost.values,w=(B.cost>0).values)); print(d.groupby('q').agg(straight=('st','mean'),won=('w','mean'),avg=('c','mean')).round(3).T.to_string())
    S.setdefault('A',[]).append(pd.Series(s,index=B.index)); S.setdefault('T',[]).append((b,np.quantile(m.predict_proba(A[fc])[:,1],[.9,.8,.7])))
sc=pd.concat(S['A']).reindex(R.index).values; th=dict(S['T'])
for j,x in enumerate((10,20,30)):
    chg=sc>=R.per.map(lambda p:th[p][j]).values; report('1 refuse learned risk',f'riskiest {x}%',R,np.where(chg,np.nan,R.cost),chg,np.ones(len(R),bool))
# 2 confirm
for z,x in (('05',.5),('10',1),('20',2)):
    for g,ctl in ((R,''),(Q,'random+plain'),(C1,'real+plain')):
        t=g[f'cf_t{z}'].values; up=g[f'cf_up{z}'].values
        new=np.where(t<0,np.nan,g[f'cf_c{z}'].values) if ctl else np.where((t<0)|(g.hold.values<=t),np.nan,((g.cost.values+100.3)/(100+up)-1)*100-.0+0); 
        if not ctl: new=np.where(np.isfinite(new),(g.cost.values+.3+100)/(100+up)*100-100-.3,np.nan)
        for per in ('odd','even','early'):
            for e in (0,1):
                m=(g.per==per).values&(g.exp==e).values; k=m&np.isfinite(new); tab.append(dict(idea='2 confirm',setting=f'+{x}%',who=ctl or 'real',per=per,days='exp' if e else 'oth',trades=int(m.sum()),changed=int(k.sum()),was_avg=g.cost.values[m].mean(),gain=new[k].mean(),over_random=g.cost.values[k].mean(),straight=100*g.straight.values[m&~np.isfinite(new)].mean(),winners_lost=int((g.cost.values[m&~np.isfinite(new)]>0).sum()),losers=int((g.cost.values[m&~np.isfinite(new)]<=0).sum())))
        if not ctl:
            for d,ix in g.groupby('day').indices.items(): n=new[ix]; rows.append(('2 confirm',f'+{x}%','ALL_DISTINCT(avg per trade)',d,round(g.cost.values[ix].mean(),3),round(np.nanmean(n) if np.isfinite(n).any() else 0,3),len(ix)))
            mp=pd.Series(new,index=g.trade.values)
            for bk in ('apex_edge','spot_orb45','c20_9y','random_entry'):
                f=F[(F.book==bk)&F.trade.isin(mp.index)]
                for d,q in f.groupby('day'): rows.append(('2 confirm',f'+{x}%',bk,d,round((np.prod(1+q.cost/100)-1)*100,3),round((np.prod(1+mp[q.trade].dropna()/100)-1)*100,3),len(q)))
# cuts
def cuts(g,ctl,sj):
    op=lambda h:(g.hold.values>h+1)
    for x in (2,4,6): c=op(60)&(g.r60.values<=-x); report('3 cut at 60 s if down',f'-{x}%',g,np.where(c,g.r61-.3,g.cost),c,op(60),ctl)
    for h in (60,120,180): c=op(h)&(g[f'k{h}'].values<1); report('4 cut if never +1%',f'{h//60} min',g,np.where(c,g[f'r{h+1}']-.3,g.cost),c,op(h),ctl)
    for x in (4,8,12): c=op(60)&(g.nif60.values<=-x); report('5 cut at 60 s if Nifty against',f'{x} pts',g,np.where(c,g.r61-.3,g.cost),c,op(60),ctl)
    ip=.5*g.nif60.values/g.b_px.values*100; dn=op(60)&(g.r60.values<=-3); ix=ip<=.5*(g.r60.values+.25)
    for nm,c in (('index explains',dn&ix),('index does not explain',dn&~ix),('either',dn)): report('8 cut by cause',nm,g,np.where(c,g.r61-.3,g.cost),c,op(60),ctl)
    if sj is not None:
        for j,x in enumerate((10,20,30)): c=op(60)&(sj[0]<=g.per.map(lambda p:sj[1][p][j]).values); report('6 learned judge at 60 s',f'worst {x}%',g,np.where(c,g.r61-.3,g.cost),c,op(60),ctl)
fj=fc+['r10','r20','r30','r45','r60','k30','k60','nif60','fu60','iv60','ot60']; P=[];TH={}
G=R[R.hold>61]
for a,b in FOLDS:
    A,B=tr(G,a),tr(G,b); y=(A.cost-(A.r61-.3)).clip(-30,40); m=HR(**par).fit(A[fj],y); p=m.predict(B[fj]); TH[b]=np.quantile(m.predict(A[fj]),[.1,.2,.3]); P.append(pd.Series(p,index=B.index)); yb=B.cost-(B.r61-.3)
    ms=HC(**par).fit(A[fj],A.straight); print(f'judge at 60 s {a}->{b}: predicted v real remaining r={np.corrcoef(p,yb)[0,1]:+.3f}; straight AUC {auc(B.straight,ms.predict_proba(B[fj])[:,1]):.3f}; still open {len(B)}, remaining avg {yb.mean():+.2f}')
sj=pd.concat(P).reindex(R.index).fillna(99).values; cuts(R,'',(sj,TH)); cuts(Q,'random+plain',None); cuts(C1,'real+plain',None)
# 7 one fact
for a,b in FOLDS:
    A,B=tr(R,a),tr(R,b); z=[]
    for f in fc[:-2]:
        for q,s in ((.2,-1),(.8,1)):
            t=A[f].quantile(q); c=(s*(A[f]-t)>=0); 
            if c.sum()>.05*len(A): z.append((A.cost[c].mean(),A.straight[c].mean(),f,s,t))
    z.sort(); print(f'7 chosen on {a}:',[(f,'high' if s>0 else 'low',round(float(t),2),round(x,2)) for x,_,f,s,t in z[:3]])
    for j,(x,_,f,s,t) in enumerate(z[:3]): c=(s*(R[f]-t)>=0).values&(R.per==b).values; report('7 refuse one fact',f'rank {j+1} chosen on {a}: {f} {"high" if s>0 else "low"}',R[R.per==b],np.where(c,np.nan,R.cost)[(R.per==b).values],c[(R.per==b).values],np.ones((R.per==b).sum(),bool))
T=pd.DataFrame(tab).round(2); T.to_csv(W+'tests.csv',index=False); X=pd.DataFrame(rows,columns='idea setting book day old_day_pct new_day_pct changed_trades'.split()); X.to_csv(W+'rules.csv',index=False)
pd.set_option('display.width',260); pd.set_option('display.max_colwidth',44)
print(T[(T.idea!='2 confirm')&(T.who=='real')].to_string(index=False)); print(T[(T.idea!='2 confirm')&(T.who!='real')&(T.days=='all')][['idea','setting','who','per','changed','gain','over_random','lo','hi','winners_lost','better']].to_string(index=False)); print(T[T.idea=='2 confirm'].dropna(axis=1,how='all').to_string(index=False))
