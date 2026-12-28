"""Document 195, 'Did a broken support line discriminate among those 80?': my own calculation from its description."""
from core import *
from collections import Counter
def fee(q,v,buy,day): return 1.18*(20*math.ceil(q/(3510 if day<'2026-11-02' else 1755))+.0003563*v)+v*(.00003 if buy else .0015)
A=cohorts()['Account']; rows=[]
for r in A:
    p=P[key(r)]; q=r['qty']; day=r['day']; tf=bool(r['true_fill']); paid=r['fill_entry'] if tf else r['entry']; sold=r['fill_exit'] if tf else r['exit']
    net=r['net_rs'] if tf else (sold-paid)*q-fee(q,paid*q,True,day)-fee(q,sold*q,False,day)
    lo=p['lo']; i,j=p['i'],p['j']; L=np.round(p['px'].astype(float),2); age=p['age']; b,bq,a,aq=L[:,1],L[:,2],L[:,3],L[:,4]
    ok=(age==0)&(b>0)&(a>=b)&(bq>0)&(aq>0)&(a<=b*1.05)&np.isfinite(b+bq+a+aq); k=np.flatnonzero(ok[i+1-lo:j-lo])+i+1-lo; t=k+lo+p['base']+1-r['t_in']; to=r['t_out'] or r['t_in']+r['hold_s']; dur=to-r['t_in']
    opp=max(0,j-i-1); gap=int(np.max(np.diff(np.r_[i,k+lo,j]))-1) if len(k) else 999
    good=bool(len(k)) and not r['gap'] and abs(100*(L[i-lo,0]/paid-1))<=1 and len(k)/max(1,opp)>=.8 and gap<=10 and t[0]<=5
    S=r['sr_in']['sup'][0][0] if r['sr_in'] and r['sr_in'].get('sup') else None; Z=r['sr_in']['res'][0][0] if r['sr_in'] and r['sr_in'].get('res') else None
    sc=t[a[k]<S][0] if S and (a[k]<S).any() else None; rc=t[b[k]>Z][0] if Z and (b[k]>Z).any() else None
    m=(bq[k]>=q); n60=t60=None
    if m.any() and dur>=60:
        tt=t[m]; h=np.searchsorted(tt,60,'right')-1
        if h>=0 and tt[h]>=57: t60=tt[h]; bb=b[k][m][h]; n60=(bb-paid)*q-fee(q,paid*q,True,day)-fee(q,bb*q,False,day)
    vs=(b[k]-paid)*q-np.array([fee(q,paid*q,True,day)+fee(q,x*q,False,day) for x in b[k]]) if len(k) else np.array([])
    rows.append(dict(r=r,good=good,net=net,n60=n60,t60=t60,S=S,Z=Z,sc=sc,rc=rc,paid=paid,best=(vs[m].max() if m.any() else None),k=len(k)))
print('trades',len(rows),'usable',sum(x['good'] for x in rows),'sum of results',round(sum(x['net'] for x in rows),2))
N=[x for x in rows if x['good'] and x['n60'] is not None and x['n60']<0]; print('red at one minute with the whole quantity bid for:',len(N),'won',sum(x['net']>0 for x in N),'lost',sum(x['net']<=0 for x in N),'sum of result minus mark',round(sum(x['net']-x['n60'] for x in N)))
def show(nm,X): print(nm,len(X),'won',sum(x['net']>0 for x in X),'result minus mark',round(sum(x['net']-x['n60'] for x in X)),'days',len({x['r']['day'] for x in X}))
no=[x for x in N if not x['S']]; br=[x for x in N if x['S'] and x['sc'] is not None and 0<x['sc']<=x['t60']]; nb=[x for x in N if x['S'] and not (x['sc'] is not None and 0<x['sc']<=x['t60'])]
show('no support recorded',no); show('support broken by the mark',br); show('not broken',nb)
print('largest recoveries among the broken:',[(x['r']['day'],x['r']['time_in'],round(x['net']-x['n60'])) for x in sorted(br,key=lambda x:x['n60']-x['net'])[:6]])
s=sorted((x['net']-x['n60'] for x in br),reverse=True); print('without the best 1, 2, 3:',[round(sum(s[n:])) for n in (1,2,3)],'middle one',round(float(np.median(s))),'better than the mark',sum(v>0 for v in s))
for d,h in (('2026-12-08','10:09:01'),('2026-12-15','09:47:06'),('2026-12-21','10:09:48'),('2026-12-24','09:28')):
    for x in rows:
        r=x['r']
        if r['day']==d and r['time_in'].startswith(h): print(d,r['time_in'],r['rr'],r['strike'],'src',r['src'],'paid',x['paid'],'support',x['S'],'broken at',None if x['sc'] is None else round(x['sc'],1),'resistance',x['Z'],'passed at',None if x['rc'] is None else round(x['rc'],1),'mark 60 s',None if x['n60'] is None else round(x['n60']),'best whole-quantity mark',None if x['best'] is None else round(x['best']),'result',round(x['net'],2),r['reason'][:60])
pickle.dump([{k:v for k,v in x.items() if k!='r'}|dict(key=key(x['r']),day=x['r']['day'],time=x['r']['time_in']) for x in rows],open(W+'a1.pkl','wb'))
# range of the difference in the share of winners, days drawn again
D=sorted({x['r']['day'] for x in N}); rg=np.random.default_rng(20); ix={d:i for i,d in enumerate(D)}
def cnt(X,f):
    v=np.zeros(len(D)); 
    for x in X: v[ix[x['r']['day']]]+=f(x)
    return v
w1,n1,w2,n2,m1,m2=cnt(br,lambda x:x['net']>0),cnt(br,lambda x:1),cnt(nb,lambda x:x['net']>0),cnt(nb,lambda x:1),cnt(br,lambda x:x['net']-x['n60']),cnt(nb,lambda x:x['net']-x['n60'])
I=rg.integers(0,len(D),(10000,len(D))); f=lambda v:v[I].sum(1)
with np.errstate(all='ignore'):
    q=100*(f(w1)/f(n1)-f(w2)/f(n2)); print('winners broken minus not broken, points: %.0f'%(100*(w1.sum()/n1.sum()-w2.sum()/n2.sum())),'range %.0f to %.0f'%tuple(np.nanpercentile(q,[2.5,97.5])))
    print('sum result minus mark, broken: %.0f'%m1.sum(),'range %.0f to %.0f'%tuple(np.percentile(f(m1),[2.5,97.5])),'| not broken %.0f'%m2.sum(),'range %.0f to %.0f'%tuple(np.percentile(f(m2),[2.5,97.5])))
