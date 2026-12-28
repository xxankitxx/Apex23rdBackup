import pickle,numpy as np,pandas as pd,os,sys
sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']; import bench30 as Q
L30,E16=Q.L30,Q.E16; ROW=[]; rng=np.random.default_rng(11)
dy=lambda v:((1+np.asarray(v,float)/100).prod()-1)*100
Y=pd.read_pickle('y.pkl').sort_values('t_in'); allp=Y.copy()
def line(idea,name,old,new,ch,ds):
    z=np.array([new[d]-old[d] for d in ds]); m=z[rng.integers(0,len(z),(4000,len(z)))].mean(1)
    for d in ds: ROW.append((idea,name,'c20_9y',d,round(old[d],3),round(new[d],3),ch.get(d,0)))
    return f'day gain {z.mean():+.2f} ({np.percentile(m,5):+.1f}..{np.percentile(m,95):+.1f}) odd {z[::2].mean():+.2f} even {z[1::2].mean():+.2f} no best {(z.sum()-z.max())/max(1,len(z)-1):+.2f} changed {sum(ch.get(d,0) for d in ds)} on {sum(ch.get(d,0)>0 for d in ds)} days'
def refuse(idea,name,cls,cond,P=None):
    for per,ds in (('30',L30),('early',E16)):
        T=Y[Y.day.isin(ds)]; C=T[T.exp==cls]; r=C[cond(C)]; k=T.drop(r.index); g=lambda t:t.groupby('day').cost.apply(dy).reindex(ds).fillna(0)
        if not len(C): continue
        a,b=g(T),g(k); t=line(idea,('expiry ' if cls else 'other ')+name,a,b,r.groupby('day').size().to_dict(),ds)
        lg=lambda t:np.log1p(t.cost/100).groupby(t.day).sum().reindex(ds).fillna(0).values; di={d:i for i,d in enumerate(ds)}; full=lg(T); lc=np.log1p(C.cost.values/100); dc=C.day.map(di).values; w=[]
        for _ in range(2000):
            j=rng.permutation(len(C))[:len(r)]; f=full.copy(); np.subtract.at(f,dc[j],lc[j]); w.append((np.exp(f)-1).mean()*100)
        print(f'{idea} {name:14s} {"exp" if cls else "norm"} {per:5s} refused {len(r)} losers {(r.cost<=0).sum()} winners {(r.cost>0).sum()} avg {r.cost.mean():+.2f} kept {C.drop(r.index).cost.mean():+.2f} | {t} | beats random drop {np.mean(np.array(w)<b.mean())*100:.0f}%')
for cls in (False,True):
    P=Y[(Y.exp==cls)&Y.day.isin(L30)]; days=L30; odd=set(L30[::2])
    for q in (.9,.8,.67):
        a=P.over180.quantile(q); refuse('A',f'top{round(100-100*q)}% >={a:.2f}',cls,lambda C:C.over180>=a)
        t=[]
        for nm,s in (('odd->even',True),('even->odd',False)):
            lim=P[P.day.isin(odd)==s].over180.quantile(q); J=P[P.day.isin(odd)!=s]; r=J[J.over180>=lim]; t.append(f'{nm} line {lim:.2f}: {len(r)} refused, {(r.cost<=0).sum()} lost, {r.cost.mean():+.2f}, rest {J.drop(r.index).cost.mean():+.2f}')
        print('    ',' | '.join(t))
    for w in (5,10,20): refuse('E',f'n{w}<0',cls,lambda C:C[f'n{w}']<0)
refuse('B','nifty<15',True,lambda C:C.sp150<15); refuse('B','nifty<20',True,lambda C:C.sp150<20); refuse('B','no own break',True,lambda C:C.brk<0)
if os.path.exists('tape.pkl'):
    O=pickle.load(open('tape.pkl','rb')); ex=sorted({r[0] for r in O['copy']})
    for n,v in O.items():
        if n in('copy',) or n.startswith('rnd'): continue
        v=pd.DataFrame(v,columns='day t new old'.split()); idea=n[0]
        for per,ds in (('30',[d for d in ex if d in L30]),('early',[d for d in ex if d in E16])):
            x=v[v.day.isin(ds)]
            if not len(x): continue
            a=x.groupby('day').old.apply(dy).reindex(ds).fillna(0); b=x.groupby('day').new.apply(dy).reindex(ds).fillna(0)
            if idea=='C': a=a*0
            print(f'{n:6s} {per:5s} n {len(x)} lost {(x.new<=0).sum()} (was {(x.old<=0).sum()}) avg {x.new.mean():+.2f} (was {x.old.mean():+.2f}) saved {((x.new>0)&(x.old<=0)).sum()} winners lost {((x.new<=0)&(x.old>0)).sum()} |',line(idea,n,a,b,x[abs(x.new-x.old)>.01].groupby('day').size().to_dict(),ds))
    for n in ('rnd','rndF5','rndF10','rndF15'):
        x=pd.DataFrame(O[n],columns='day t new old'.split()); print(n,len(x),round(x.new.mean(),2),'was',round(x.old.mean(),2))
def two(files,mode):
    O={}
    for f in files:
        if not os.path.exists(f): return print('missing',f)
        for k,v in pickle.load(open(f,'rb')).items(): O.setdefault(k,[]).extend(v)
    S=lambda x:x.groupby('day').net.sum(); b=pd.DataFrame([r[:5] for r in O['base']],columns='day m s net over'.split()); ds=sorted(b.day.unique()); hf=ds[len(ds)//2]
    def rep(n,a,c,ch):
        z=(c-a); m=z.values[rng.integers(0,len(z),(3000,len(z)))].mean(1); print(f'2y {mode} {n:12s} day {z.mean():+.2f} ({np.percentile(m,5):+.2f}..{np.percentile(m,95):+.2f}) first {z[z.index<hf].mean():+.2f} second {z[z.index>=hf].mean():+.2f} odd {z.values[::2].mean():+.2f} even {z.values[1::2].mean():+.2f} changed {ch}')
        for d in z.index: ROW.append((n[0],f'2y {n}','c20_9y copy',d,round(a[d],3),round(c[d],3),''))
    print('2y',mode,'base',len(b),'lost',(b.net<=0).sum(),'avg',round(b.net.mean(),2),'days',len(ds),'link over/net',round(b[['over','net']].corr('spearman').iloc[0,1],3)); a=S(b).reindex(ds).fillna(0)
    r_=pd.DataFrame([r[:5] for r in O['rnd']],columns='day m s net over'.split()); print('   random',len(r_),round(r_.net.mean(),2),'link',round(r_[['over','net']].corr('spearman').iloc[0,1],3))
    for q in (.9,.8,.67):
        l=b.over.quantile(q); r=b[b.over>=l]; rr=r_[r_.over>=l]; print(f'   A line {l:.2f}: refused {len(r)} lost {(r.net<=0).sum()} won {(r.net>0).sum()} avg {r.net.mean():+.2f} kept {b.drop(r.index).net.mean():+.2f}; random buys above line {len(rr)} {rr.net.mean():+.2f} below {r_.drop(rr.index).net.mean():+.2f}'); rep(f'A top{round(100-100*q)}%',a,S(b.drop(r.index)).reindex(ds).fillna(0),len(r))
    if mode=='norm':
        for l in (1.,1.5,2.): r=b[b.over>=l]; print(f'   A fixed {l}: {len(r)} lost {(r.net<=0).sum()} avg {r.net.mean():+.2f} kept {b.drop(r.index).net.mean():+.2f}')
    for n in O:
        if n[0] in 'DFC' :
            x=pd.DataFrame([r[:4] for r in O[n]],columns='day m s net'.split()); print(f'   {n} trades {len(x)} lost {(x.net<=0).sum()} avg {x.net.mean():+.2f}'); rep(n,a if n[0]!='C' else a*0,S(x).reindex(ds).fillna(0),len(x))
        elif n.startswith('rnd') and n!='rnd': print('   ',n,'change per random buy',round(np.mean([r[3] for r in O[n]]),2))
two(['t2_norm.pkl'],'norm'); two(['t2_exp1.pkl','t2_exp2.pkl'],'exp')
pd.DataFrame(ROW,columns='idea,setting,book,day,old_day_pct,new_day_pct,changed_trades'.split(',')).to_csv('rules.csv',index=False); print(len(ROW))
