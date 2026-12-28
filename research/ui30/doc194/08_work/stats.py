import json
from collections import Counter
from statistics import median
def q(a,p):
    a=sorted(a); return a[min(len(a)-1,int(p*len(a)))] if a else None
for d in ('23','24'):
  for want in ('held','flat'):
    n=0;S=Counter();sc=[];w=[];cov=[];miss=Counter();F=Counter();cls=Counter();fut=Counter();unv=[];resp=Counter();flip=0;m1=[];missw=[]
    prim=0;kept=0;wrong=Counter();pulled=Counter();fl=Counter();ev=Counter();cash=Counter();b10=0;fpts=0;ex=Counter();exg=Counter()
    for l in open(f'D:/ApexOptions/data/evidence/2026-12-{d}.jsonl',encoding='utf8'):
        r=json.loads(l)
        if (r['trade'] is not None)!=(want=='held') or 'votes' not in r or r['halted']: continue
        hh=(r['at']+19800)%86400
        if hh>=15.5*3600: S['after1530']+=1; continue
        n+=1; v=r['votes']; s=v[1] or {}; f=v[2] or {}
        if s.get('scored') is None or s['scored']==0: S['none']+=1
        else:
            sc.append(s['scored']);w.append(s['w_1m']);cov.append(s['covered'])
            flip+=s['can_flip'] or 0
            if s.get('miss_sector_w'): miss[s['miss_sector']]+=1; missw.append(s['miss_sector_w'])
            if s['w_1m']<90:b10+=1
            prim+=s['src_primary']>0; kept+=s['kept']>0 if 'kept' in s else 0
            S['50scored']+=s['scored']==50; S['all50']+=s.get('all50')=='1111'
            S['full15']+=s['full_15m']==50
        cls[f.get('own_class')]+=1; fut[f.get('fut_class')]+=1
        ex[f.get('exit_verdict')]+=1
        x=f.get('own_response')
        if x:
            pulled[(f['own_class'],'PULLED' in (f.get('engine_cls') or ''))]+=1
        if f.get('resp_unverified_pct') is not None: unv.append(f['resp_unverified_pct'])
        if f.get('strong_class'): ev[f['strong_class']]+=1
        # disagreement of stocks row with grade etc
    print('==',d,want,'n',n,dict(S))
    if sc: print(' scored med/p10/min',median(sc),q(sc,.1),min(sc),'w1m med/p10/min',median(w),q(w,.1),min(w),'covered med/p10',median(cov),q(cov,.1),'<90%w',b10,'can_flip',flip,'primary used',prim)
    print(' miss sector',miss.most_common(5),'w med/max',median(missw) if missw else None,max(missw,default=None))
    print(' own',cls.most_common()); print(' fut',fut.most_common()); print(' resp by class,pulled',pulled.most_common())
    print(' unverified pct: n',len(unv),'>=50',sum(u>=50 for u in unv),'100',sum(u==100 for u in unv),'med',median(unv) if unv else None)
    print(' strong',ev.most_common(8)); print(' exit',ex.most_common())
