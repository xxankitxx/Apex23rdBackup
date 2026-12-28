import sys, glob, warnings, numpy as np, pandas as pd; warnings.filterwarnings('ignore')
W='D:/ApexOptions/research/loss30/agents/16_work/'; sys.path[:0]=['D:/ApexOptions/research/loss30',W]
src=open(W+'test.py').read().split('# 1 learned refusal')[0]; exec(src)
g=R[(R.exp==0)&(R.hold>61)].copy(); g['gain']=g.r61-.3-g.cost; g['ov']=g.gain-g.groupby('day').gain.transform('mean'); g['fam']=''
fb=F.merge(g[['trade','r60','nif60','gain','ov','i','per']],on='trade')
fams={'12-minute breakout':'spot_dc12','Leader':'c20_|RAW|_c20','swing (Pullback, t28, dual, level)':'apex_edge|edge_|spot_pb|t28|spot_dual|lvl_','order flow, breadth':'n01|n02|n06','stock futures, recruit':'s01|s03','p02 p05':'p02|p05','fade':'fade_switch','first-minutes premium':'spot_ft','opening range':'spot_orb45','practice accounts':'conductor|trial'}
for nm,cond in (('Nifty 12+ against at 60 s',fb.nif60<=-12),('down 4 %+ at 60 s',fb.r60<=-4)):
    c=fb[cond]; print('\n'+nm,'other days. separate buys = same contract and second counted once')
    rows=[]
    for f,p in list(fams.items())+[('ALL','.')]:
        q=c[c.book.str.contains(p,regex=True)]; q=q if f in('practice accounts','ALL') else q[~q.book.str.startswith('conductor')]; u=q.groupby(['day','rr','strike','i']).agg(gain=('gain','mean'),ov=('ov','mean'),cost=('cost','mean'),per=('per','first')).reset_index()
        if len(u)<8: continue
        z=u.groupby('day').gain.sum(); lo,hi=boot(u.day.values,u.gain.values); a=u.groupby('per').gain.mean()
        rows.append(dict(family=f,buys=len(u),days=u.day.nunique(),gain=u.gain.mean(),lo=lo,hi=hi,over_random=u.ov.mean(),wo_best_day=(z.sum()-z.max())/len(u),odd=a.get('odd'),even=a.get('even'),early=a.get('early'),better=(u.gain>0).sum(),winners_hit=(u.cost>0).sum(),days_better=(z>0).sum()))
    print(pd.DataFrame(rows).round(2).to_string(index=False))
# 1b: does the same score also pick good RANDOM buys (then it is the market, not the books)? and what is it
S=[];SQ=[]
for a,b in FOLDS:
    A,B,C=tr(R,a),tr(R,b),tr(Q,b); m=HC(**par).fit(A[fc],A.straight); p=pd.Series(m.predict_proba(B[fc])[:,1],index=B.index); S.append(p.groupby(B.exp).rank(pct=True)); sq=pd.Series(m.predict_proba(C[fc])[:,1],index=C.index); th_=p.groupby(B.exp).quantile(.2); SQ.append(sq<=C.exp.map(th_))
R['risk']=pd.concat(S).reindex(R.index); Q['safe']=pd.concat(SQ).reindex(Q.index)
print('\n1b, plain exit 1 (same exit on both): real safest fifth and random buys with an equally safe score, against the same day')
for nm,X_,saf,c in (('real',R,R.risk<=.2,'c1'),('random',Q,Q.safe,'c1'),('real own exit',R,R.risk<=.2,'cost')):
    dm=X_[c]-X_.groupby('day')[c].transform('mean')
    for e in (0,1):
        for per in ('odd','even','early'):
            k=saf&(X_.exp==e)&(X_.per==per); 
            if k.sum()>20: lo,hi=boot(X_.day.values[k],dm.values[k]); print(nm,'exp' if e else 'oth',per,int(k.sum()),X_.day[k].nunique(),'avg %.2f over same day %.2f (%.2f to %.2f)'%(X_[c][k].mean(),dm[k].mean(),lo,hi))
k=R.exp==1; d=pd.DataFrame({'safest':R[k&(R.risk<=.2)][fc].median(),'rest':R[k&(R.risk>.2)][fc].median()}); d['gap']=(d.safest-d.rest)/R[k][fc].std(); print(d.reindex(d.gap.abs().sort_values(ascending=False).index).head(8).round(2).to_string())
print('expiry safest fifth by book share:',F[F.trade.isin(R[k&(R.risk<=.2)].trade)].book.value_counts().head(10).to_dict())
# rows for the added settings and the effect on the live and main books
X=pd.read_csv(W+'rules.csv'); X=X[~X.idea.isin(['1b keep safest fifth','3b cut -4% non-expiry'])]; new=[]
c3=(R.exp==0)&(R.hold>61)&(R.r60<=-4); n3=np.where(c3,R.r61-.3,R.cost)
for d_,ix in R.groupby('day').indices.items():
    r=R.iloc[ix]; kp=(r.risk<=.2).values; new.append(('1b keep safest fifth','20%','ALL_DISTINCT(avg per trade)',d_,round(r.cost.mean(),3),round(r.cost[kp].mean(),3) if kp.any() else 0,int((~kp).sum()))); new.append(('3b cut -4% non-expiry','-4%','ALL_DISTINCT(avg per trade)',d_,round(r.cost.mean(),3),round(n3[ix].mean(),3),int(c3.values[ix].sum())))
mp=pd.Series(n3,index=R.trade.values); cm=pd.Series(c3.values,index=R.trade.values); ks=pd.Series((R.risk<=.2).values,index=R.trade.values)
for b in ('apex_edge','spot_orb45','c20_9y','random_entry','spot_dc12_t12'):
    f=F[(F.book==b)&F.trade.isin(mp.index)]
    for d_,q in f.groupby('day'):
        new.append(('3b cut -4% non-expiry','-4%',b,d_,round((np.prod(1+q.cost/100)-1)*100,3),round((np.prod(1+mp[q.trade].values/100)-1)*100,3),int(cm[q.trade].sum())))
        new.append(('1b keep safest fifth','20%',b,d_,round((np.prod(1+q.cost/100)-1)*100,3),round((np.prod(1+q.cost[ks[q.trade].values]/100)-1)*100,3),int((~ks[q.trade]).sum())))
X=pd.concat([X,pd.DataFrame(new,columns=X.columns)]); X.to_csv(W+'rules.csv',index=False); print('rules rows',len(X),'settings',X.groupby(['idea','setting']).ngroups)
X['g']=X.new_day_pct-X.old_day_pct; X['per']=np.where(X.day.isin(L.L30),'last30','early'); T=X[X.book.isin(['apex_edge','spot_orb45','c20_9y'])].pivot_table(index=['idea','setting'],columns=['book','per'],values='g',aggfunc='mean').round(2); print(T.to_string())
