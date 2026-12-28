"""Do rankings and decisions change if ret_pct is replaced by the honest net? Works on in-memory copies only."""
import os,sys,copy,json,datetime; os.environ['APEX_PORT']='9770'; sys.path.insert(0,'D:/ApexOptions'); sys.dont_write_bytecode=True
import numpy as np,pandas as pd
d=pd.read_csv('tr.csv',low_memory=False)
from apex import config
from apex.engine.tradecard import leaders as L
# 1 daily three best other books at the close (sum of trade %, as the card), voice books only
V=[b for b in d.book.unique() if L.is_voice(b)]; z=d[d.book.isin(V)]
c1=c3=days=0; det=[]; sg=0;keep=[]
for day,g in z.groupby('day'):
    def top(c):
        a=g.groupby('book').agg(s=(c,'sum'),l=(c,lambda x:(x<=0).sum())).reset_index(); a['s']=a.s.round(1); return a.sort_values(['s','l','book'],ascending=[False,True,True])
    A,H=top('ret'),top('p_hon'); a,h=list(A.book[:3]),list(H.book[:3]); days+=1; c1+=a[0]!=h[0]; c3+=set(a)!=set(h)
    m=H.set_index('book').s; neg=[b for b,s in zip(A.book[:3],A.s[:3]) if s>0 and m[b]<=0]; sg+=len(neg)>0; keep.append(len(set(a)&set(h)))
    if a[0]!=h[0]: det.append((day,a[0],round(A.s.iloc[0],1),round(m[a[0]],1),'->',h[0],H.s.iloc[0]))
print('LEADERS days',days,'first place changes',c1,'top-3 set changes',c3,'a top-3 book really lost',sg,'avg kept',np.mean(keep)); [print(x) for x in det]
P=pd.read_csv('daypct.csv'); P=P[~P.book.str.startswith(('conductor','trial_'))]; q=P[(P.rule>0)&(P.hon<=0)]; print('BOOK DAYS green by rule',(P.rule>0).sum(),'of',len(P),'really red',len(q),'reverse',((P.rule<=0)&(P.hon>0)).sum())
# 2 learning report: challengers, KILL replacement, controls
from apex.engine import learning as LE
days_=LE._load_days(); s=LE.load_state(); hon={(r.day,r.book,r.time_in,r.key):r.p_hon for r in d.itertuples()}
def run(f):
    LE._r=f; ch=LE.challengers(s); al=config.CHALLENGER_ALPHA/len(ch); R=[]
    for v in ch: R.append((v,)+LE.paired_test(days_,v,s['champion'],s['champion_since'],al,first=LE._first_counted(s)))
    al2=[(sum(f(t) for tr in days_.get(v,{}).values() for t in tr),v) for v in config.VARIANTS if v not in s['retired'] and v not in config.CONTROLS and v not in config.SUMMIT_AUXILIARY and days_.get(v)]
    ctr=[f(t) for dd,tr in days_['conductor'].items() if LE._counts(dd,s) for t in tr]
    con=[(c,)+LE.paired_test(days_,s['champion'],c,s['registered'],config.CHALLENGER_ALPHA/3) for c in config.CONTROLS]
    sur=sum(1 for v in config.VARIANTS if (x:=[f(t) for tr in days_.get(v,{}).values() for t in tr]) and sum(x)<=LE.sprt_lines(len(x))[1])
    return R,max(al2),(len(ctr),sum(ctr)),con,sur
r0=LE._r
for bk,dd in days_.items():
    for dy,tr in dd.items():
        for t in tr: t['_h']=hon.get((dy,bk,t['time_in'],t['key']))
miss=sum(t['_h'] is None for b in days_.values() for tr in b.values() for t in tr); print('unmatched',miss)
h=lambda t:t['_h'] if t['_h'] is not None else r0(t)
a,b=run(r0),run(h); LE._r=r0
for n,x in(('rule',a),('honest',b)):
    R=x[0]; print(n,'challengers passing',sum(r[-1] for r in R),'| leave-one-out yes',sum(r[-2] for r in R),'| ahead of conductor',sum(r[2]>0 for r in R),'| top 5 by t',[(r[0],round(r[2],2),round(r[3],2)) for r in sorted(R,key=lambda r:-r[3])[:5]]); print('  best surviving record',x[1],'conductor',x[2],'books at KILL',x[4]); print('  controls',[(c[0],round(c[2],2),round(c[3],2)) for c in x[3]])
# 3 seven-test standard
from apex.conductor import score as SC,register,diary
from apex.engine import defects
bk,_=diary.load_days('D:/ApexOptions/data'); dec,_=defects.load_declared(); reg=SC.expand_family_rules(register.load())
print('type',type(bk)); k0=next(iter(bk)); print(k0,type(bk[k0]))
A=SC.score_all(reg,bk,dec)
n=m=0
def walk(o,path=()):
    if isinstance(o,dict):
        if 'ret_pct' in o and 'time_in' in o: yield path,o
        else:
            for k,v in o.items(): yield from walk(v,path+(k,))
    elif isinstance(o,(list,tuple)):
        for v in o: yield from walk(v,path)
for path,t in walk(bk):
    x=[hon.get((p,q,t['time_in'],t['key'])) for p,q in((path[0],path[1]),(path[1],path[0]))]; x=[y for y in x if y is not None]
    n+=1
    if x: t['ret_pct']=x[0]
    else: m+=1
print('rows',n,'unmatched',m); B=SC.score_all(reg,bk,dec)
for x,y in zip(A,B):
    f=lambda r:(r['verdict'],[(w['window'],w['passed'],w['summary'].get('ret_r'),w['summary'].get('ret_f'),''.join(k[0:2] for k,v in w['tests'].items() if v['pass'])) for w in r.get('windows') or []])
    print(x['id'],'CHANGED' if x['verdict']!=y['verdict'] else '',f(x),f(y))
# 4 bench verdicts
from apex.engine import conductor as C
for b in sorted(C.filler_rules()):
    for e in(False,True):
        rows=C.bench_rows(b) if hasattr(C,'bench_rows') else None
        print('bench',b,e,C.bench_verdict(b,'9999-12-31',e))
