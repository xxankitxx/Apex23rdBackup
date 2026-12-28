"""Follow-ups: how the call's own scaling lands at entry, a partial total from the readings that were recorded, and the two pair leads without their best days."""
import io,contextlib,re
src=open('D:/ApexOptions/research/live23dec/L/analyse.py',encoding='utf-8').read().split('def distinct')
exec(src[0])
rest='def distinct'+src[1]
exec(rest.split('res=[]')[0])
u=lambda x:max(-1,min(1,x))
F='forecast (up minus down, 5 min)';R='reach (target first minus stop first)';C='conditions COUSIN (4 of its 5 inputs)';S='side-now COUSIN (2 of its 4 inputs)';B='books agree (screen rule, share)'
M={F:lambda v:u(v/25),R:lambda v:u(v/50),C:lambda v:v/5,S:lambda v:v/4,B:lambda v:v}
pair=[t for t in T if t['book'] in PAIR]
print('scaled value at entry, the pair')
for n,f in M.items():
    x=np.array([f(t['r'][n]) for t in pair if t['r'].get(n) is not None]);print(n,len(x),'mean %.2f  below0 %.0f%%  above0 %.0f%%'%(x.mean(),100*(x<0).mean(),100*(x>0).mean()))
def tot(t):
    v=[f(t['r'][n]) for n,f in M.items() if t['r'].get(n) is not None]
    return 100*np.mean(v) if len(v)>=4 else None
names2=['partial total']
for t in T: t['r']['partial total']=tot(t)
names.append('partial total')
A=distinct(T)
for g,nm in((pair,'pair'),(A,'all distinct')):
    g=[t for t in g if t['r'].get('partial total') is not None]
    x=np.array([t['r']['partial total'] for t in g]);r=np.array([t['ret'] for t in g]);d=np.array([t['day'] for t in g])
    print(nm,len(g),len(set(d)),'days')
    for a,b,l in((-999,-20,'away'),(-20,20,'cheaper'),(20,999,'take')):
        m=(x>=a)&(x<b) if l!='away' else x<=-20
        if m.any():print('  ',l,m.sum(),'trades',len(set(d[m])),'days %.0f%% won avg %+.1f'%(100*(r[m]>0).mean(),r[m].mean()))
    us=sorted(set(d));ix={q:i for i,q in enumerate(us)};di=np.array([ix[q] for q in d]);q1,q2=np.quantile(x,[1/3,2/3]);lab=np.where(x<=q1,0,np.where(x>q2,2,1))
    bs=np.array([stat(lab,(r>0)*100.,r,np.bincount(rng.integers(0,len(us),len(us)),minlength=len(us))[di].astype(float)) for _ in range(2000)])
    print('   thirds: high-low',stat(lab,(r>0)*100.,r,np.ones(len(r))),'90%',np.nanquantile(bs,[.05,.95],axis=0).round(1).tolist())
for n in(F,B):
    ts=[t for t in pair if t['r'].get(n) is not None]
    x=np.array([t['r'][n] for t in ts]);r=np.array([t['ret'] for t in ts]);q1,q2=np.quantile(x,[1/3,2/3])
    print(n,'cuts',q1,q2)
    for b in PAIR:
        for l,m in(('low',x<=q1),('mid',(x>q1)&(x<=q2)),('high',x>q2)):
            k=m&np.array([t['book']==b for t in ts]);print('  ',b,l,k.sum(),'%.0f%% %+.1f'%(100*(r[k]>0).mean(),r[k].mean()) if k.any() else '')
    top=sorted(((r[i],ts[i]['day'],ts[i]['book'],round(x[i],1)) for i in range(len(ts))),reverse=True)[:5];print('  best',top)
    for drop in(1,3):
        k=np.ones(len(ts),bool)
        for z in top[:drop]:k&=~((r==z[0])&(x>q2))
        h=k&(x>q2);lo=k&(x<=q1);print('  high-low avg without best',drop,'of the high third: %+.1f'%(r[h].mean()-r[lo].mean()))
c=[(t['r'][C],t['r'][S]) for t in A if C in t['r'] and S in t['r']];print('corr conditions/side-now cousins',np.corrcoef(np.array(c).T)[0,1])
fb=[(t['r'][F],t['r'][B]) for t in pair if t['r'].get(F) is not None and t['r'].get(B) is not None];print('pair corr forecast/books',np.corrcoef(np.array(fb).T)[0,1])
# forecast age at entry, pair
