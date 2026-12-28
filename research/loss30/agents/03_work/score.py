import pickle,glob,numpy as np,pandas as pd,csv
rng=np.random.default_rng(5); cp=lambda v:(np.prod(1+np.asarray(v,float)/100)-1)*100 if len(v) else 0.
def load(p):
    S=[];o={};c=[]
    for f in p:
        a,b,d=pickle.load(open(f,'rb')); S=S or a; o.update(b); c+=d
    return S,o,c
rows=[]; A=pd.read_pickle('A.pkl')
def rep(tag,o,S,g,days_split):
    days=sorted({k[3] for k in o if k[0][0]=='0'}); base={e:{d:o[('0 base','as today',e,d)] for d in days} for e in(5,0)}
    for e in(5,0): 
        c=np.array([g(t,'cost') for d in days for t in base[e][d]]); print(f"{tag} BASE {'t12' if e else 'first'}: trades {len(c)} lost {(c<=0).sum()} avg {c.mean():+.2f} day {np.mean([cp([g(t,'cost') for t in base[e][d]]) for d in days]):+.2f}")
    for n,t,_ in S:
        if n[0]=='0': continue
        for e in(5,0):
            if (n,t,e) not in {k[:3] for k in o}: continue
            Z=[];ch=[];dr=[];lost=[0,0];c=[];cd=0
            for d in days:
                b=base[e][d]; w=o.get((n,t,e,d),b); x=[g(q,'cost') for q in b]; y=[g(q,'cost') for q in w]; kb={(g(q,'i'),g(q,'q')) for q in b}; kw={(g(q,'i'),g(q,'q')) for q in w}; k=len(kb^kw); ob,nb=cp(x),cp(y); Z.append(nb-ob); ch.append(k); cd+=k>0; c+=y
                lost[0]+=sum(v>0 for v in x)-sum(v>0 for v in y); lost[1]+=sum(v<=0 for v in x)-sum(v<=0 for v in y)
                m=min(len(x),len(y)); dr.append([cp(rng.permutation(x)[:m])-ob for _ in range(60)] if m<len(x) else [0]*60)
                rows.append([n,t,('spot_dc12_t12' if e else 'spot_dc12_t12_first')+(' 2-year' if tag=='two' else ''),d,round(ob,2),round(nb,2),k])
            Z=np.array(Z); dr=np.array(dr); r=Z[rng.integers(0,len(Z),(2000,len(Z)))].mean(1); q=dr.mean(0); c=np.array(c)
            print(f"{tag} {n} {t} {'t12' if e else 'first'}: "+' '.join(f"{a} {Z[m].mean():+.1f}(rd {dr[m].mean():+.1f})" for a,m in days_split(days).items())+f" | all {Z.mean():+.2f} [{np.percentile(r,5):+.1f},{np.percentile(r,95):+.1f}] nobest {(Z.sum()-Z.max())/(len(Z)-1):+.2f} rand>=ours {(q>=Z.mean()).mean():.2f} | trades {len(c)} lost {(c<=0).sum()} avg {c.mean():+.2f} wins lost {lost[0]} losers saved {lost[1]} changed {sum(ch)} on {cd} days")
def split(days):
    L=days[-30:]; return dict(odd=np.array([d in L[::2] for d in days]),even=np.array([d in L[1::2] for d in days]),early=np.array([d not in L for d in days]))
def ctl(tag,c,j):
    x=pd.DataFrame(c); print(tag,'random entries:',x.groupby([1,2])[j].agg(['size','mean']).round(2).to_string().replace('\n',' ; '))
gt=lambda q,k:q[k]; g2=lambda q,k:{'i':q[0],'q':q[2],'cost':q[3]}[k] if isinstance(q,tuple) else q[k]
S,o,c=load(sorted(glob.glob('res_*.pkl'))); s8,o8,_=load(['res8.pkl']); o.update(o8); rep('tape',o,S+s8,gt,split); ctl('tape',c,3)
b=[t for k,v in o.items() if k[0][0]=='0' for t in v]; q=pd.DataFrame(b); print(q.groupby(q.dte==0)[['cost','before','pts']].mean())
S,o,c=load(sorted(glob.glob('two_[0-9].pkl'))); s8,o8,_=load(['two8.pkl']); o.update(o8); rep('two',o,S+s8,g2,lambda D:dict(firsthalf=np.arange(len(D))<len(D)//2,secondhalf=np.arange(len(D))>=len(D)//2)); ctl('two',c,3)
# ideas 1 and 7: refusals on the books' own records (weather facts), no knock-on trades
M=pd.read_pickle('M.pkl'); import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L; F=L.facts(); F=F[F.book.isin(['spot_dc12_t12','spot_dc12_t12_first'])]; F=F.assign(ts=F.t_in.round(2)).merge(M[['day','strike','rr','ts']+[c for c in M if c in('w_force_level_dist','w_sign_out_share300','w_kyle_lambda','w_bn300')]],on=['day','strike','rr','ts'],how='left')
def ff(col,k):
    v=M[col].astype(float); q=np.nanpercentile(v,[20,40,60,80]); x=F[col].astype(float); return x.notna()&(np.searchsorted(q,x)==k-1)
R=[('1 best parts of the scan','force_level_dist fifth 4',ff('w_force_level_dist',4)),('1 best parts of the scan','sign_out_share300 fifth 1',ff('w_sign_out_share300',1)),('1 best parts of the scan','kyle_lambda fifth 1',ff('w_kyle_lambda',1))]
print('bn300 abs quantiles',F.w_bn300.astype(float).describe().round(3).to_dict()); R+=[('7 Bank Nifty agrees',f'{x} %',F.w_bn300.astype(float)>=x) for x in(0,.05,.1)]
F=F.assign(**{f'k{i}':r[2] for i,r in enumerate(R)})[F.w_bn300.notna().values]
for i,(n,t,_) in enumerate(R):
    for bk,x in F.groupby('book'):
        D=sorted(x.day.unique()); Z=[];dr=[]
        for d in D:
            y=x[x.day==d].sort_values('t_in'); a=y.cost.values; w=a[y[f'k{i}'].values.astype(bool)]; ob,nb=cp(a),cp(w); Z.append(nb-ob); dr.append([cp(rng.permutation(a)[:len(w)])-ob for _ in range(100)]); rows.append([n,t,bk,d,round(ob,2),round(nb,2),len(a)-len(w)])
        Z=np.array(Z); dr=np.array(dr); m=split(D); K=x[x[f'k{i}'].astype(bool)]
        print(n,t,bk[8:],' '.join(f"{a} {Z[v].mean():+.1f}(rd {dr[v].mean():+.1f})" for a,v in m.items() if v.any()),f"rand>=ours {(dr.mean(0)>=Z.mean()).mean():.2f} kept {len(K)} lost {(K.cost<=0).sum()} avg {K.cost.mean():+.2f} winners refused {((x.cost>0)&~x[f'k{i}'].astype(bool)).sum()}")
with open('rules.csv','w',newline='') as f: w=csv.writer(f); w.writerow('idea setting book day old_day_pct new_day_pct changed_trades'.split()); w.writerows(rows)
