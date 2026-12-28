"""follow-up 2: the failed-break books added to the pair every day, one by one, with controls"""
from lib24 import *; import glob; from two import load,legs,run,rng90
r0=np.random.default_rng(9); OUT=[]; W='D:/ApexOptions/research/shadow30/agents/'; T=live(); H=pd.read_pickle('two.pkl'); H=H[H.day.isin(X.index)]
c=[]
for f in glob.glob(W+'02_work/h_2*.pkl'):
    R,_,_=pickle.load(open(f,'rb')); c+=[('ctl_any',t['day'],t['t_in'],t['t_out'],t['sg'],t['cost']) for t in R.get(('I7c','mid'),[])]
C=pd.DataFrame(c,columns=H.columns); C=C[C.day<'2026-10-17']; print('random side and time, same exits:',len(C),'lost',(C.cost<=0).sum(),'avg',round(C.cost.mean(),2))
C['book']='ctl'+C.groupby('day').cumcount().astype(str); H=pd.concat([H,C[C.book!='ctl_any']])
PR=('apex_edge','orb_right'); allb=['orbfade','rev_fbreak','fade20','ch_break','noise_brk','sq_expand','leader','spot_dc12_t12','itm_vw','ctl0','ctl1','ctl2','ctl3','ctl4','random']
for nm,Z,ds in (('2y',H,sorted(H.day.unique())),('30 days',T,L.L30)):
    G=legs(Z); P=np.array([run(G,PR,d,0) for d in ds]); A=np.arange(len(ds))%2==0
    for ad in [(b,) for b in allb]+[('orbfade','rev_fbreak'),('c20_9y',),('random_entry',)]:
        if not any((b,d) in G for b in ad for d in ds): continue
        w=np.array([run(G,PR+ad,d,0) for d in ds]); z=w-P; u=np.array([run(G,ad,d,0) for d in ds]); s=np.sort(z)
        print(f"{nm} pair + {'+'.join(ad)}: losing days {(P<0).sum()}->{(w<0).sum()} day {P.mean():+.2f}->{w.mean():+.2f} gain {z.mean():+.2f} ({rng90(z)}) odd/even {z[A].mean():+.2f}/{z[~A].mean():+.2f} halves {z[:len(z)//2].mean():+.2f}/{z[len(z)//2:].mean():+.2f} w/o best {s[:-1].mean():+.2f} w/o best five {s[:-5].mean():+.2f} days changed {(z!=0).sum()} | alone {u.mean():+.2f} a day")
        if ad[0] in('orbfade','rev_fbreak'): OUT.extend(('4 follow-up: added every day','+'.join(ad)+' '+nm,'pair plus',d,round(a,3),round(b,3),int(abs(a-b)>1e-9)) for d,a,b in zip(ds,P,w))
o=H[H.book=='orbfade'].copy(); o['q']=pd.PeriodIndex(o.day,freq='Q').astype(str); print(o.groupby('q').cost.agg(['size',lambda v:(v<=0).sum(),'mean']).round(2).T.to_string()); v=np.sort(o.cost); print('orbfade 2y without best 2/5/10',[round(v[:-k].mean(),2) for k in(2,5,10)],'range',rng90(v),'extra cost 0.5:',round(v.mean()-.5,2))
pd.DataFrame(OUT,columns='idea setting book day old_day_pct new_day_pct changed_trades'.split()).to_csv('r_add.csv',index=False)
