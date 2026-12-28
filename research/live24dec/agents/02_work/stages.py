"""Every saved stage of 23 and 24 Dec, last copy of each, with the call, its readings and when held-exit rows give more."""
import json,sys
sys.stdout.reconfigure(encoding='utf-8')
for d in ('2026-12-23','2026-12-24'):
    last={}; sup=0; ex=None; ks=set()
    for l in open(f'D:/ApexOptions/data/evidence/{d}.jsonl',encoding='utf-8'):
        if '"stages"' not in l and '"call"' not in l: continue
        r=json.loads(l); ks|=set(r)
        st=r.get('stages')
        if st:
            for k,v in (st.items() if isinstance(st,dict) else st): last[k]=v
    print('==',d,len(last),sorted(ks))
    for k,v in last.items():
        print(k)
        for s,x in v.items():
            if isinstance(x,dict): print('  ',s,x.get('clock'),x.get('decision_t'),'net',x.get('net'),x.get('grade'),json.dumps(x.get('call')),x.get('note'),x.get('reason'))
