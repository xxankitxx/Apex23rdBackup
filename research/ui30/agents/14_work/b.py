# trades: what each row said at entry vs account result; other-values checks
import json,collections
for d in ('2026-12-23','2026-12-24'):
    C=collections.Counter();n=0;tr={};px={};side=collections.Counter()
    sup=collections.Counter();lead=collections.Counter();maxrun=collections.Counter();cur=collections.Counter()
    for l in open(f'D:/ApexOptions/data/evidence/{d}.jsonl',encoding='utf8'):
        try:r=json.loads(l)
        except Exception: continue
        if 'reading' not in r: continue
        n+=1
        if r.get('stages'):
            for k,v in r['stages']:
                for a,b in v.items(): tr.setdefault(k,{})[a]=b
        v=r.get('votes') or []
        if len(v)==6 and v[0].get('scope'):
            C['v']+=1
            C['chart_confirmed']+=bool(v[0].get('chart_confirmed'));C['setups']+=bool(v[0].get('setups'))
            C['oi_age>90']+=(v[3].get('oi_age_s')or 0)>90
            C['sup']+=v[4].get('sup_level') is not None;C['res']+=v[4].get('res_level') is not None
            C['room_tested']+=v[4].get('room_tested_pts') is not None
            C['sellzero']+=v[5].get('sell_value')==0
            sup[v[2].get('exit_verdict')]+=1;C['cash50']+=(v[1].get('fresh')or 0)>=45
            C['cover']+=bool(v[5].get('sell_possible_covering'))
        for x in (r.get('peers'),):
            if x:side[(x.get('state'),tuple((q['book'],q['state']) for q in x.get('rows',[])))]+=1
    print(d,n,{k:round(c/C['v'],3) for k,c in C.items()},C['v']);print(sup.most_common(),side.most_common(8))
    for k,v in tr.items():
        print(k[:110]);
        for a,b in v.items():
            b=b if isinstance(b,dict) else {}
            print('   ',a,b.get('clock'),b.get('net') and round(b['net'],1),b.get('score') and round(b['score'],1),b.get('grade'),(b.get('call') or {}).get('b'),(b.get('call') or {}).get('total'),b.get('gap'))
