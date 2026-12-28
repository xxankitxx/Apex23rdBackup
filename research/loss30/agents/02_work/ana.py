from lb import *
import pickle,glob,csv
R=pickle.load(open('live.pkl','rb')); H={}; 
for f in sorted(glob.glob('h_*.pkl')):
    r,ds=pickle.load(open(f,'rb')); [H.setdefault(k,[]).extend(v) for k,v in r.items()]; H.setdefault('days',[]).extend(ds)
rng=np.random.default_rng(1); W=csv.writer(open('rules.csv','w',newline='')); W.writerow('idea,setting,book,day,old_day_pct,new_day_pct,changed_trades'.split(','))
DS={'30':Q.L30,'16':Q.E16,'2y':sorted(set(H.get('days',[])))}
def dd(t,c='cost'):
    if not len(t): return pd.Series(dtype=float)
    t=t.dropna(subset=[c]); return t.groupby('day')[c].apply(lambda v:((1+v/100).prod()-1)*100)
def line(idea,st,book,old,new,cn='cost',ctl=None,drop=None):
    for w,ds in DS.items():
        a=old[old.day.isin(ds)]; b=new[new.day.isin(ds)].dropna(subset=[cn])
        if not len(a): continue
        x,y=dd(a).reindex(ds).fillna(0),dd(b,cn).reindex(ds).fillna(0); z=(y-x).values; m=np.array([z[rng.integers(0,len(z),len(z))].mean() for _ in range(1500)])
        if cn!='cost': cd=b[b[cn]!=b.cost].groupby('day').size(); ch=int((b[cn]!=b.cost).sum()); sv=int(((b.cost<=0)&(b[cn]>0)).sum()); wl=int(((b.cost>0)&(b[cn]<=0)).sum()); pt=b[cn].sum()-b.cost.sum()
        else:
            k=set(zip(b.day,b.t_in,b.get('K',b.sg))); g=~pd.Series(list(zip(a.day,a.t_in,a.get('K',a.sg))),index=a.index).isin(k); cd=a[g].groupby('day').size(); ch=int(g.sum()); sv=int((g&(a.cost<=0)).sum()); wl=int((g&(a.cost>0)).sum()); pt=b.cost.sum()-a.cost.sum()
        c=''
        if drop is not None and ch:                                     # the same number dropped at random
            di=a.day.map({q:n for n,q in enumerate(ds)}).values; lg=np.log1p(a.cost.values/100); q=[]
            for _ in range(200):
                kp=np.ones(len(a),bool); kp[rng.choice(len(a),ch,False)]=False; q.append((np.expm1(np.bincount(di[kp],lg[kp],len(ds)))*100-x.values).mean())
            c=f' | random drop {np.mean(q):+.2f}, beaten {100*np.mean(np.array(q)<z.mean()):.0f}%'
        if ctl and w in ctl: c+=f' | control/trade {ctl[w]:+.2f}'
        print(f'{idea:3}{st!s:>5} {book[:9]:9} {w}: lost {(a.cost<=0).sum()}/{len(a)}->{(b[cn]<=0).sum()}/{len(b)}  avg {a.cost.mean():+.2f}->{b[cn].mean():+.2f}  day {z.mean():+.2f} ({np.percentile(m,5):+.1f},{np.percentile(m,95):+.1f}) odd {z[::2].mean():+.2f} even {z[1::2].mean():+.2f} nobest {(z.sum()-z.max())/(len(z)-1):+.2f} days+{(z>0).sum()}/-{(z<0).sum()} chg {ch}: losers {sv} winners {wl} pts {pt:+.0f}{c}')
        for q_,o,n in zip(ds,x.values,y.values): W.writerow([idea,st,book,q_,round(o,3),round(n,3),int(cd.get(q_,0))])
T=lambda k:pd.concat([pd.DataFrame(R.get(k,[])),pd.DataFrame(H.get(k,[]))],ignore_index=True)
orb_,ft_,rd,ct=T('orb'),T('spot_ft_prem10'),T('random_entry'),T('ctl')
def pd_(t,f):                                                           # per-trade gap between refused and kept in a control book
    return {w:(t[t.day.isin(ds)&~f].cost.mean()-t[t.day.isin(ds)&f].cost.mean()) for w,ds in DS.items() if len(t[t.day.isin(ds)&f])}
for s in(20,30,40): line('J1',s,'spot_ft_prem10',ft_,ft_[ft_.n300<s],drop=1,ctl=pd_(rd,rd.n300>=s))
for s in(10,15,20): line('J2',s,'orb_right',orb_,orb_[orb_.n300>=s],drop=1,ctl=pd_(ct,ct.n300<s))
for s in(1.5,3,5):
    line('J3',s,'spot_ft_prem10',ft_,ft_[ft_.x120<s],drop=1,ctl=pd_(rd,rd.x120>=s)); line('J3',s,'orb_right',orb_,orb_[orb_.x120<s],drop=1,ctl=pd_(ct,ct.x120>=s))
g=lambda t,c:{w:(t[t.day.isin(ds)][c]-t[t.day.isin(ds)].cost).mean() for w,ds in DS.items() if t.day.isin(ds).any()}
for c in(5,10,15): line('J4',c,'spot_ft_prem10',ft_,ft_,f'c{c}',g(rd,f'c{c}')); line('J4',c,'orb_right',orb_,orb_,f'c{c}',g(ct,f'c{c}'))
F=pd.DataFrame(R['spot_ft_prem10'])
for s in(5,8,12): line('J5',s,'spot_ft_prem10',F,F.assign(new=F[f's{s}']),'new'); line('J5',s,'orb_right',pd.DataFrame(R['orb']),pd.DataFrame(R[('J5',s)]))
for P in(150,180,210): line('J6',P,'orb_right',orb_,T(('J6',P)),ctl=g(ct.dropna(subset=[f'P{P}']),f'P{P}'))
def pause(t,k):
    out=[]
    for d,x in t.sort_values(['day','t_in']).groupby('day'):
        l=[]; on=False
        for r in x.itertuples():
            if on and not r.ex[k]: continue
            on=False; out.append(r.Index); l.append((r.sg,r.cost<=0))
            if len(l)>1 and l[-1][1] and l[-2][1] and l[-1][0]!=l[-2][0]: on=True
    return t.loc[out]
for k,nm in enumerate(('30min','60min','day')): line('J7',nm,'spot_ft_prem10',ft_,pause(ft_,k),drop=1)
cm={w:ct[ct.day.isin(ds)].cost.mean() for w,ds in DS.items() if ct.day.isin(ds).any()}
for s in(5,10,20): line('J8',s,'orb_right',orb_,T(('J8',s)),ctl=cm)
print(cm)
print('--- facts')
A=pd.read_pickle('feat.pkl'); A['room']=(A.ask*.1/A.delta.abs()); A['per']=np.where(A.day.isin(Q.L30),'30','16')
c=[('n','size'),('avg','mean'),('lost',lambda v:(v<=0).sum())]
for b in('spot_ft_prem10','orb_right','random_entry'):
    x=A[A.book==b]; print(b); print(x.groupby(['per',pd.cut(x.room,[0,12,18,25,30,60])],observed=True).cost.agg(c).round(2).T.to_string()); 
    if b!='orb_right':
        print(x.groupby(['per',x.zero.astype(bool)]).cost.agg(c).round(2).T.to_string()); print('slip',x.groupby(['per',pd.cut(x.slip,[-99,0,.5,1,99])],observed=True).cost.agg(c).round(2).T.to_string())
for w,ds in DS.items():
    x=orb_[orb_.day.isin(ds)]; print('ORB by price paid',w,x.groupby(pd.cut(x.ask,[0,110,150,180,210,999]),observed=True).cost.agg(c).round(2).T.to_string())
y=T(('J6',180)); print({w:round(float(((y[y.day.isin(ds)].ask<180).mean())),2) for w,ds in DS.items()})
f=ft_; print(f.groupby([np.where(f.day.isin(DS['2y']),'2y','rec'),pd.cut(f.n300,[-99,10,20,30,40,999])]).cost.agg(c).round(2).to_string())
