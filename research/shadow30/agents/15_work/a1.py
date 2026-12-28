from lib import *; import pickle
T=load(); T.to_pickle(W+'T.pkl'); rows=[]
P=['apex_edge','spot_orb45']; L=Q.L30; E=Q.E16
# as traded
raw=walk(T,P); 
# today's -10 % stop on every opening range trade that ran without it
N=T.copy(); 
for ix,r in N[(N.book=='spot_orb45')&(N.day<'2026-12-02')].iterrows():
    c,t,h=own_exit(r,sl=10)
    if h: print('stop put on',r.day,r.rr,int(r.strike),'was %.1f now %.1f'%(r.cost,c)); N.loc[ix,['cost','t_out','ret']]=[c,t,c]
base=walk(N,P); base.to_pickle(W+'base.pkl'); N.to_pickle(W+'N.pkl')
for nm,x in(('as traded',raw),('with todays stop',base)):
    for d,ds in(('30',L),('16 early',E)):
        v=dayv(x[x.day.isin(ds)],ds); print(nm,d,Q.card(x[x.day.isin(ds)]),'mean day over all sessions %.2f'%v.mean(),'compounded x%.2f'%np.prod(1+v/100),'without best day x%.2f'%(np.prod(1+v/100)/(1+v.max()/100)))
print(base[base.day.isin(L)].assign(tm=lambda x:pd.to_datetime(x.t_in+19800,unit='s').dt.strftime('%H:%M:%S'))[['day','tm','book','rr','strike','cost','peak_bid','reason']].to_string())
def pf(r): return own_exit(r,arm=10,floor=3)
def swap(books,f):
    X=N.copy()
    for ix,r in X[X.book.isin(books)].iterrows():
        c,t,h=f(r)
        if h: X.loc[ix,['cost','t_out','ret']]=[c,t,c]
    return X
Xf=swap(P,pf); Xp=swap(['spot_orb45'],lambda r:own_exit(r,tp=20,sl=10,hold=1800,keep_src=False)); Xf.to_pickle(W+'Xf.pkl'); Xp.to_pickle(W+'Xp.pkl')
def mv(r):
    D=B.day(r['day']); 
    s=D.spot; i=D.sec(r['trig']); o=s[900:905]; o=o[o>0]
    if r['book']!='spot_orb45' or not len(o): return False
    return (s[i]/o[0]-1)*100*(1 if r['rr']=='CE' else -1)>=.5
R={('A','pf 10/3'):walk(Xf,P),('C','pp'):walk(Xp,P),('D','pl 0.5'):walk(N,P,skip=mv),('H','pp+pl'):walk(Xp,P,skip=mv)}
F=P+['ts_c20_9y','noise_brk']
R[('B','p4 rest2')]=walk(N,F,rest=2); R[('B','p4 no rest')]=walk(N,F); R[('B','p4 rest1')]=walk(N,F,rest=1)
# ts_c20_9y starts 17 Nov and noise_brk 2 Dec: before that the slot is empty
R[('F','p4 yields')]=walk(N,F,rest=2,give={'ts_c20_9y','noise_brk'}); R[('F','c20_9y yields')]=walk(N,P+['c20_9y'],give={'c20_9y'}); R[('F','random yields')]=walk(N,P+['random_entry'],give={'random_entry'})
for (i,s),x in R.items():
    print('---',i,s)
    nm={'A':'conductor_pf','B':'conductor_p4','C':'conductor_pp','D':'conductor_pl','H':'pair','F':'conductor_p4'}[i]
    o=cmp(base,x,L,nm,rows,i,s); show(o)
    o=cmp(base,x,E,'  16 early'); show(o)
    l=L[13:]; o=cmp(base,x,l,'  from 2 Dec'); show(o)
pickle.dump((R,rows),open(W+'R.pkl','wb'))
for k in[('A','pf 10/3'),('B','p4 rest2'),('C','pp'),('D','pl 0.5')]:
    x=R[k]; x=x[x.day=='2026-12-24']; print(k,round(float(Q.daily(x).iloc[0]),2),[(pd.to_datetime(r.t_in+19800,unit='s').strftime('%H:%M:%S'),pd.to_datetime(r.t_out+19800,unit='s').strftime('%H:%M:%S'),r.book,round(r.cost,2)) for r in x.itertuples()])

def det(nm,a,b):
    A=a[a.day.isin(L)].copy(); Bx=b[b.day.isin(L)].copy(); A['q']=A.t_in.round(0); Bx['q']=Bx.t_in.round(0); m=A.merge(Bx[['day','book','q','cost']],on=['day','book','q'],how='outer',suffixes=('','_n'),indicator=True)
    both=m[m._merge=='both']; ch=both[(both.cost-both.cost_n).abs()>.02]; go=m[m._merge=='left_only']; ad=m[m._merge=='right_only']
    print(nm,'| re-priced',len(ch),'losers made winners',int(((ch.cost<=0)&(ch.cost_n>0)).sum()),'winners made losers',int(((ch.cost>0)&(ch.cost_n<=0)).sum()),'winners made smaller',int(((ch.cost>0)&(ch.cost_n<ch.cost)).sum()),'gain on losers %+.0f on winners %+.0f'%((ch.cost_n-ch.cost)[ch.cost<=0].sum(),(ch.cost_n-ch.cost)[ch.cost>0].sum()),'| gone',len(go),'of them winners',int((go.cost>0).sum()),'sum %+.0f'%go.cost.sum(),'| added',len(ad),'lost',int((ad.cost_n<=0).sum()),'sum %+.0f'%ad.cost_n.sum())
    return go,ad,ch
for k,x in R.items(): go,ad,ch=det(k,base,x); (print(go[['day','book','rr','strike','cost']].to_string()) if k[0]=='D' else None)
f=T[(T.day.isin(L))&T.book.isin(P)]; 
flt={'2026-11-25','2026-12-01','2026-12-10'}; bb=base[base.day.isin(L)]; w=bb[(bb.book=='spot_orb45')&bb.day.isin(flt)]; print('opening range trades on the three wrong-range days',w[['day','rr','cost']].values.tolist())
