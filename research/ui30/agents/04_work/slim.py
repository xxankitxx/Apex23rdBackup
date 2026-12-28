import json,pickle
out={}
for d in ('23','24'):
    R=[]
    for l in open(f'D:/ApexOptions/data/evidence/2026-12-{d}.jsonl',encoding='utf8'):
        r=json.loads(l)
        o={k:r.get(k) for k in('at','received','trade','contract','reading','detail','other','halted','guard','stages','gaps','ageRejected','skipped','stream','recovery','gatewayBuild','worker','activity','peers','sequence','dials')}
        v=r.get('votes')
        if v: o['fv']={k:v[2].get(k) for k in('scope','exit_verdict','top_bid','top_shown','own_volume','size_test')}; o['sc']=[x.get('scope') for x in v]
        R.append(o)
    out[d]=R
pickle.dump(out,open('slim.pkl','wb'))
