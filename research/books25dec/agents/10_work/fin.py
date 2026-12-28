from sim import *
import pickle,time
hm=lambda t:time.strftime('%H:%M:%S',time.gmtime(t+19800))
V,E,out,rnd=pickle.load(open('s1.pkl','rb')); N=np.array([[x[0] for x in o] for o in out]); ok=np.isfinite(N[:,0]); V2,O2,_=pickle.load(open('two.pkl','rb')); N2=np.array([o[4] for o in O2]); e2=np.array([o[1] for o in O2]); g2=np.array([o[0] for o in O2])
rk=lambda a,b:pd.Series(a).rank().corr(pd.Series(b).rank())
for ex,S in((True,['core','8x','y','ts','e','h','t','old']),(False,['core','8x','y','ts','t','old','pgb','v'])):
    j=[SIB.index(s) for s in S]; q=ok&(E.exp==ex).values; g=E.day.values; u=np.unique(g[q]); od=np.isin(g,u[::2]); a,b=N[q&od][:,j].mean(0),N[q&~od][:,j].mean(0); z=e2==ex; u2=np.unique(g2[z]); o2=np.isin(g2,u2[::2]); c=N2[z][:,j].mean(0)
    print('EXP' if ex else 'OTH',S,'rank agreement odd/even %.2f, tape/two years %.2f, two years odd/even %.2f'%(rk(a,b),rk(N[q][:,j].mean(0),c),rk(N2[z&o2][:,j].mean(0),N2[z&~o2][:,j].mean(0))))
    for lab,w in(('before 21 Nov',g<'2026-11-21'),('from 21 Nov',g>='2026-11-21')):
        print('  ',lab,'n',(q&w).sum(),'days',len(set(g[q&w])),{s:(round(N[q&w][:,SIB.index(s)].mean(),2),int((N[q&w][:,SIB.index(s)]<=0).sum())) for s in S})
# the +2 % lock: where the bid stood, where it was sold, and what came next (expiry days, y's exits, new lock)
R=[]
for r,o in zip(E.itertuples(),ok):
    if not o or not r.exp: continue
    D=B.day(r.day); k=D.ix[B.key(r)]; s=D.sec(r.t_in); P=prep(D,k,s,D.ask[k,s],r.rr=='CE',True,r.strike,12,0); n,h,w=run(P,'y')
    if w!='FLOOR': continue
    f=fl_y(P,'y'); j=h-2; b=P['b']; a=P['D'].bid[k,s+h:s+h+600]
    R.append((r.main,r.day,P['g'][j]*100,f[j]*100,P['r'][j]*100,n+B.FEES,n,(np.nanmax(a)/b[h-1]-1)*100,(a[-1]/b[h-1]-1)*100,(np.nanmin(a)/b[h-1]-1)*100))
R=pd.DataFrame(R,columns='main day peak floor bid_seen sold net next_best next_end next_low'.split()); print('lock sales, expiry',len(R),'days',R.day.nunique()); m=R[R.peak<60]
for n,x in(('all distinct',m),('c20_9y',m[m.main])): print(n,len(x),x.median(numeric_only=True).round(2).to_dict(),'mean floor %.2f seen %.2f sold %.2f net %.2f'%(x.floor.mean(),x.bid_seen.mean(),x.sold.mean(),x.net.mean()),'ended as loss',(x.net<=0).sum(),'next 10 min end mean %.2f'%x.next_end.mean())
T=B.trades()
x=T[(T.book.isin(['c20_9y']))&(T.day>='2026-11-21')&T.reason.str.contains('BE_LOCK')&(T.dte==0)]; print('c20_9y real BE_LOCK from 21 Nov',len(x),'net mean %.2f'%x.net.mean(),'lost',(x.net<=0).sum())
S=T[T.book.isin(['ts_c20_9y'])&T.reason.str.contains('STALL')&~T.reason.str.contains('LOCK')].copy(); y=T[T.book=='c20_9y']; Q=[]
for r in S.itertuples():
    z=y[(y.day==r.day)&(y.strike==r.strike)&(y.rr==r.rr)&((y.t_in-r.t_in).abs()<=3)]
    if len(z): z=z.iloc[0]; Q.append((r.day,hm(r.t_in),r.rr,int(r.strike),r.entry,r.exit,hm(r.t_out),r.net,z.exit,hm(z.t_out),z.net,z.reason))
Q=pd.DataFrame(Q,columns='day in rr k buy ts_sold at ts_net y_sold y_at y_net y_why'.split()); print(Q.round(2).to_string()); print('stall sales matched',len(Q),'days',Q.day.nunique(),'ts sum %.0f y sum %.0f'%(Q.ts_net.sum(),Q.y_net.sum()))
# second by second, two worst
for d,t0,k0,rr in(('2026-11-23','09:59:25',25700,'PE'),('2026-12-15','13:43:05',26000,'PE')):
    r=T[(T.book=='c20_9y')&(T.day==d)&(T.strike==k0)&(T.rr==rr)]; r=r[r.t_in.map(hm)==t0].iloc[0]; D=B.day(d); k=D.ix[B.key(r)]; i,j=D.sec(r.t_in),D.sec(r.t_out); p=i+int(np.nanargmax(D.bid[k,i:j+1])); fs=smooth(D); sg=-1
    print(d,t0,rr,k0,'buy',r.entry); [print('  ',hm(D.base+q),'bid %.2f %+.1f%% nifty since buy %+.1f'%(D.bid[k,q],(D.bid[k,q]/r.entry-1)*100,sg*(fs[q]-fs[i]))) for q in sorted({i,p,*range(p,j+1,max(4,(j-p)//8)),j,min(j+300,B.N-1)})]
