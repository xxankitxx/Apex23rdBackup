from g import *
M,T,bk,ac=pickle.load(open(H+'M.pkl','rb')); U=json.load(open(H+'U.json'))['U']; rng=np.random.default_rng(6); P1=ser(['apex_edge','orb_right']); V=[b for b in U if b not in('apex_edge','orb_right')]
X=M.loc[L30,V]; p=P1[L30].values; gr=lambda x:np.log(np.maximum(1+((x+p[:,None])/2)/100,.02)).mean(0); s=gr(X.values); o=X.values[::2]; e=X.values[1::2]
a=pd.Series(np.log(np.maximum(1+(o+p[::2,None])/200,.02)).mean(0),V); b=pd.Series(np.log(np.maximum(1+(e+p[1::2,None])/200,.02)).mean(0),V)
print('partner link odd/even, all %.2f; among the better half on odd %.2f, better half on even %.2f'%(a.rank().corr(b.rank()),a[a>a.median()].rank().corr(b[a>a.median()].rank()),a[b>b.median()].rank().corr(b[b>b.median()].rank())))
idle=gr(np.zeros((30,1)))[0]; print('partners better than an IDLE account: 30 days %d of %d, odd %d, even %d, both %d'%((s>idle).sum(),len(V),(a>np.log(1+p[::2]/200).mean()).sum(),(b>np.log(1+p[1::2]/200).mean()).sum(),((a>np.log(1+p[::2]/200).mean())&(b>np.log(1+p[1::2]/200).mean())).sum()),[v for v in V if a[v]>np.log(1+p[::2]/200).mean() and b[v]>np.log(1+p[1::2]/200).mean()])
X0=X.values-X.values.mean(0); z=[]
for _ in range(2000):
    i=rng.integers(0,30,30); x=(X0[i]+p[i,None])/2; z.append(np.log(np.maximum(1+x/100,.02)).mean(0).max()-np.log(1+p[i]/200).mean())
print('best partner gain over idle %.4f (%s); partners with no edge give as good a best one %.0f %%'%(s.max()-idle,V[s.argmax()],100*np.mean(np.array(z)>=s.max()-idle)))
for v in ('sq_expand','orbfade','rev_fbreak','c20_9y','m1.5_s0.5'):
    t=sorted([(r['cost'],d) for d in L30 for r in L.legs(v,d)],reverse=True); x=(X[v]+p)/2; dd=X[v].idxmax(); print(v,'trades',len(t),'lost',sum(c<=0 for c,_ in t),'best',[(round(float(c),1),d[5:]) for c,d in t[:3]],'group day %.2f, without its best day %.2f (idle %.2f), without its best two trades %.2f'%(x.mean(),x.drop(dd).mean(),(p/2).mean(),x.mean()-sum(c for c,_ in t[:2])/60))
# bad trades of the members
F=L.facts(); G=F[F.book.isin(['apex_edge','spot_orb45','c20_9y','orbfade','sq_expand'])&(F.period=='last30')].drop_duplicates('trade').copy(); G['n60']=G.nifty60
f=lambda t:pd.to_datetime(t+19800,unit='s').dt.strftime('%H:%M:%S'); G['tin']=f(G.t_in); G['tout']=f(G.t_out); cols='day book tin tout rr strike ask cost peak_bid t_peak after10 prem60 vs_avg10 n60 dip60 iv_rise reason'.split()
A=G[G.how=='STRAIGHT'].nsmallest(5,'cost'); D=G[(G.cost<=0)&G.dear].nsmallest(5,'cost'); K=G[(G.cost<=0)].nlargest(5,'peak_bid')
for n,x in (('STRAIGHT',A),('DEAR lost',D),('GAVE BACK',K)): print(n); print(x[cols].round(2).to_string(index=False))
print('would a check on that fact have refused it, and what else goes with it')
for q,k,s in (('n60',0,-1),('prem60',None,1),('vs_avg10',None,1),('iv_rise',None,1)):
    for n,x in (('STRAIGHT',A),('DEAR',D)):
        lim=(0 if k==0 else x[q].median()); r=G[(G[q]<=lim) if s<0 else (G[q]>=lim)]; print(q,'<=' if s<0 else '>=',round(lim,2),'from',n,'| of the five',int(((x[q]<=lim) if s<0 else (x[q]>=lim)).sum()),'| refuses',len(r),'on',r.day.nunique(),'days, lost',(r.cost<=0).sum(),'winners',(r.cost>0).sum(),'avg %.2f; kept avg %.2f'%(r.cost.mean(),G.drop(r.index).cost.mean()))
# tape check of three group days
def tape(d,rr,k,a,z):
    D=L.B.day(d); key=next((q for q in D.ix if str(int(float(k))) in str(q) and str(q).endswith(rr[0].upper()+'E')),None); i=D.ix[key]; b,q=D.bid[i],D.ask[i]; print(d,key,a,z,'ask %.2f'%q[a],'bid in %.2f'%b[a],'best bid %.2f at +%d s'%(np.nanmax(b[a+1:z+1]),np.nanargmax(b[a+1:z+1])),'sold %.2f'%b[z],'Nifty',[round(float(D.spot[j]),1) for j in (a-60,a,z)] if hasattr(D,'spot') else [x for x in dir(D) if x[0]!='_'])
for b,d in (('apex_edge','2026-12-16'),('orb_right','2026-12-16'),('orb_right','2026-12-21'),('c20_9y','2026-12-21'),('orbfade','2026-12-24'),('orbfade','2026-12-10')):
    for r in L.legs(b,d):
        try: tape(d,r['rr'],r['strike'],r['a'],r['z']) 
        except Exception as e: print(b,d,repr(e)[:150])
print('iv_rise inside each book: above -0.06 against below'); H2=F[F.book.isin(['apex_edge','c20_9y','orbfade','sq_expand','spot_orb45','random_entry','spot_dc12_t12'])&F.iv_rise.notna()]
for (b,p),x in H2.groupby(['book','period']): 
    u=x[x.iv_rise>=-.06]; w=x[x.iv_rise<-.06]; print(b,p,'above n %d avg %.2f | below n %d avg %.2f'%(len(u),u.cost.mean(),len(w),w.cost.mean()))
