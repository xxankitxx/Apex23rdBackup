"""Every setting (refuse, reverse, wait, limit, neighbour strike), pooled and by family. Writes rules.csv, S.pkl"""
from a import *
X,F=load(); BK=X[X.kind=='book'].set_index('trade'); RD=X[X.kind=='random']; Q=(.95,.9,.8); CU={q:cuts(X,q) for q in Q}; LO={q:cuts(X,1-q) for q in Q}
AD=sorted(F.day.unique()); IX={d:i for i,d in enumerate(AD)}; ND=len(AD); L30=np.array([d in set(L.L30) for d in AD]); par=np.arange(ND)%2
J=F[F.fam.notna()].drop_duplicates(['trade','book']); J=J[J.trade.isin(BK.index)][['trade','book','fam','t_in']].join(BK.drop(columns=['period']),on='trade'); J['di']=J.day.map(IX); rows=[]; S=[]
def ev(idea,setting,new):
    n=np.asarray(new,float); nw=np.where(np.isnan(n),0,n); uc=cost[U]; un=n[U]; g=nw[U]-uc; c=~(un==uc); l=L30[ud]
    if not c.any(): return
    o=dict(idea=idea,setting=setting,fam=fam,exp=e)
    for nm,k in (('L30',l),('odd',l&(par[ud]==1)),('even',l&(par[ud]==0)),('E16',~l)): w=c&k; o[nm+'_n']=int(w.sum()); o[nm+'_gain']=round(g[w].mean(),2) if w.any() else np.nan
    w=c&l; G=np.bincount(ud,g*w,ND)[L30]; N=np.bincount(ud,w,ND)[L30]; o['days']=int((N>0).sum()); o['won_lost']=int((w&(uc>0)&~(nw[U]>0)).sum()); o['lost_saved']=int((w&(uc<=0)&~(nw[U]<0)).sum()); b=BI[:,:len(G)]%len(G); z=G[b].sum(1)/np.maximum(1,N[b].sum(1)); o['lo'],o['hi']=np.percentile(z,[5,95]).round(2); i=G.argmax(); o['wo_best']=round((G.sum()-G[i])/max(1,N.sum()-N[i]),2); m=np.isnan(un)&l
    o['old_avg']=round(uc[l].mean(),2); o['refuse_vs_random']=round(uc[l].mean()-uc[m].mean(),2) if m.any() else np.nan; o['new_avg_bought']=round(np.nanmean(un[l]),2)
    q=np.bincount(bd,np.log1p(np.maximum(nw,-99.9)/100),NB); b1=np.bincount(BD,np.expm1(q)*100,ND)/np.maximum(1,np.bincount(BD,minlength=ND)); has=np.bincount(BD,minlength=ND)>0; o['day_gain']=round((b1-b0)[has&L30].mean(),2); S.append(o); cn=np.bincount(ud,c,ND); nm=f"{fam:02d} {NAM[fam]}" if fam else 'ALL'; s=setting+(' expiry' if e else ' other')
    rows.extend((idea,s,nm,AD[d],round(b0[d],2),round(b1[d],2),int(cn[d])) for d in np.flatnonzero(has))
BI=np.random.default_rng(3).integers(0,10**6,(500,60))
for fam in [0]+sorted(int(x) for x in NAM):
    for e in (True,False):
        j=J[(J.exp==e)&((J.fam==fam)|(fam==0))].reset_index(drop=True)
        if not len(j): continue
        cost=j.cost.values.astype(float); U=np.flatnonzero(~j.duplicated('trade')); ud=j.di.values[U]; bd,_=pd.factorize(j.book+j.day); NB=bd.max()+1; BD=np.zeros(NB,int); BD[bd]=j.di.values
        b0=np.bincount(BD,np.expm1(np.bincount(bd,np.log1p(np.maximum(cost,-99.9)/100),NB))*100,ND)/np.maximum(1,np.bincount(BD,minlength=ND)); v={k:j[k].values.astype(float) for k in M+['w30','w60','w120','l1','l2','l3','fairgap','fg_in','fg_out','c_in','c_out']}
        for q in Q:
            for m in M: ev('1-5 refuse dear '+m,f'top{100-q*100:.0f}%',np.where(v[m]>=CU[q][m,e],np.nan,cost)); ev('reverse: refuse cheap '+m,f'bottom{100-q*100:.0f}%',np.where(v[m]<=LO[q][m,e],np.nan,cost))
        for m in ('run60','avg10','ivjump','local','smile','lead'):
            f=v[m]>=CU[.8][m,e]
            for h in (30,60,120): ev('6 wait when dear '+m,f'{h}s',np.where(f,np.nan_to_num(v[f'w{h}']),cost))
            for x in (1,2,3): ev('7 limit when dear '+m,f'{x}%',np.where(f,v[f'l{x}'],cost))
        for h in (30,60,120): ev('6c wait always',f'{h}s',np.nan_to_num(v[f'w{h}']))
        for x in (1,2,3): ev('7c limit always',f'{x}%',v[f'l{x}'])
        gi,go=v['fairgap']-v['fg_in'],v['fairgap']-v['fg_out']; ci,co=np.isfinite(v['c_in']),np.isfinite(v['c_out'])
        for th in (.25,.5,1.):
            a=(gi>=th)&ci&~(go>gi); b=(go>=th)&co&~a; ev('8 cheaper neighbour',f'{th}%',np.where(a,v['c_in'],np.where(b,v['c_out'],cost))); ev('8b cheaper, only deeper strike',f'{th}%',np.where((gi>=th)&ci,v['c_in'],cost)); ev('8d DEARER deeper strike (control)',f'{th}%',np.where((gi<=-th)&ci,v['c_in'],cost)); ev('8e DEARER further-out strike (control)',f'{th}%',np.where((go<=-th)&co,v['c_out'],cost))
        ev('8c always deeper strike','one',np.where(ci,v['c_in'],cost)); ev('8c always further-out strike','one',np.where(co,v['c_out'],cost))
S=pd.DataFrame(S); S.to_pickle(W+'S.pkl'); R=pd.DataFrame(rows,columns='idea,setting,book,day,old_day_pct,new_day_pct,changed_trades'.split(',')); R.to_csv(W+'rules.csv',index=False); print(len(S),len(R)); print('\nRANDOM CONTROL')
for e in (True,False):
    x=RD[(RD.exp==e)&RD.day.isin(L.L30)]; o=[]
    for h in (30,60,120): o.append((f'wait{h}',(x[f'w{h}'].fillna(0)-x.cost).mean()))
    for k in (1,2,3): o.append((f'limit{k}',(x[f'l{k}'].fillna(0)-x.cost).mean()))
    for th in (.25,.5,1.):
        gi,go=x.fairgap-x.fg_in,x.fairgap-x.fg_out; a=(gi>=th)&x.c_in.notna()&~(go>gi); b=(go>=th)&x.c_out.notna()&~a; n=x.cost.mask(a,x.c_in).mask(b,x.c_out); o.append((f'swap{th} n{(a|b).sum()}',(n-x.cost)[a|b].mean())); a=(gi>=th)&x.c_in.notna(); o.append((f'deeper{th} n{a.sum()}',(x.c_in-x.cost)[a].mean()))
    o+= [('always in',(x.c_in-x.cost).mean()),('always out',(x.c_out-x.cost).mean())]
    for m in ('run60','avg10','ivjump','local','smile','lead'):
        f=x[m]>=CU[.8][m,e]; o.append((m+' dear wait60',(x.w60.fillna(0)-x.cost)[f].mean())); o.append((m+' dear lim2',(x.l2.fillna(0)-x.cost)[f].mean()))
    print('EXP' if e else 'other',len(x),[(a,round(float(b),2)) for a,b in o])
