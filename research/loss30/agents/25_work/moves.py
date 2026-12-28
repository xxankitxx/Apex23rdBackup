from com import *
F=L.facts(); F=F[~F.book.str.startswith('conductor')].copy(); per=F.groupby('book').apply(lambda x:len(x)/x.day.nunique()); busy=set(per[per>10].index)|{'random_entry','futures_only'}
print('busy books left out of "caught":',sorted(busy))
rows=[]; cov=[]
for d in L.ALL:
    D=D_(d); T=F[F.day==d].copy(); T['i']=(T.t_in-D.base).astype(int)
    for sg in (1,-1):
        G=np.arange(OPEN+60,END-600,5); g=np.full(len(G),-9.); pk=np.zeros(len(G),int); kk=np.full(len(G),-1)
        for n,i in enumerate(G):
            k=pick(D,i,sg)
            if k is None: continue
            w=D.b[k,i+1:min(i+1801,END)]; j=int(np.nanargmax(w)) if np.isfinite(w).any() else 0; g[n]=(w[j]/D.a[k,i]-1)*100-.3; pk[n]=i+1+j; kk[n]=k
        cov.append((d,sg,(kk>=0).mean())); used=[]
        for n in np.argsort(-g):
            if g[n]<25: break
            i,j=G[n],pk[n]
            if any(i<v and j>u for u,v in used): continue
            used.append((i,j)); k=kk[n]; a,bst=D.a[k,i],D.b[k,j]; t=T[(T.rr==('CE' if sg>0 else 'PE'))&(T.i>=i-60)&(T.i<j)].copy()
            t['prog']=[(D.b[k,x]-a)/(bst-a) for x in t.i]
            R=dict(day=d,dte=D.dte,side='CE' if sg>0 else 'PE',start=hm(i),i=i,j=j,k=int(k),strike=int(D.keys[k].split('|')[3]),mins=round((j-i)/60,1),ask=round(float(a),1),gain=round(g[n]),pts=round((D.s[j]-D.s[i])*sg))
            for nm,q in (('all',t),('calm',t[~t.book.isin(busy)])):
                e=q[q.prog<=.4]; l=q[q.prog>.4]; win=e[e.cost>=10]
                R[nm]=('CAUGHT' if len(win) else 'IN_BUT_LITTLE' if (e.cost>0).any() else 'IN_BUT_LOST' if len(e) else 'LATE' if len(l) else 'NOBODY'); R[nm+'_early']=e.book.nunique(); R[nm+'_win']=win.book.nunique(); R[nm+'_late']=l.book.nunique(); R[nm+'_best']=round(e.cost.max(),1) if len(e) else None; R[nm+'_lateavg']=round(l.cost.mean(),1) if len(l) else None
                R[nm+'_names']=' '.join(win.sort_values('cost',ascending=False).book.drop_duplicates()[:5])
            for b in('apex_edge','spot_orb45'): q=t[t.book==b]; R[b]=' '.join(f"{c:+.1f}@{p:.1f}" for c,p in zip(q.cost,q.prog))
            rows.append(R)
M=pd.DataFrame(rows).sort_values(['day','i']); M['period']=np.where(M.day.isin(L.L30),'last30','early16'); M.to_csv(W+'moves.csv',index=False); print('share of seconds with a usable contract',pd.DataFrame(cov,columns=['d','s','c']).c.describe().round(2).to_dict())
for p,x in M.groupby('period'):
    for nm,y in (('expiry',x[x.dte==0]),('other',x[x.dte>0])):
        print(p,nm,'moves',len(y),'days',y.day.nunique(),'| calm',y.calm.value_counts().to_dict(),'| all',y['all'].value_counts().to_dict(),'| live pair in',((y.apex_edge!='')|(y.spot_orb45!='')).sum())
x=M[(M.period=='last30')]; pd.set_option('display.width',250); print(x[['day','dte','side','start','mins','strike','ask','gain','pts','calm','calm_early','calm_win','calm_late','calm_best','calm_lateavg','apex_edge','spot_orb45']].to_string(index=False))
