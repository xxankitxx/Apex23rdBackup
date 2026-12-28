"""Summarize actual Doc 197 checks. Use only the last run of each test. No simulated prices."""
import json,re,collections
from pathlib import Path
D=Path(__file__).resolve().parent
R=D.parents[2]
out=D/'results'
def get(tag):
    return {k:v for f in sorted((D/tag/'logs').glob('*_seen.json')) for k,v in json.loads(f.read_text('utf8'))['seen'].items()}
def log(tag):
    return [x for p in (D/tag/'logs').glob('*_errors.json') for x in json.loads(p.read_text('utf8'))]
def samples(tag):
    a=get(tag)
    return [(k,x,t) for k,v in a.items() for x,t in v.items() if x!='js' and not x.endswith(' each') and not k.startswith('fold_')]
def py():
    rows={}
    for f in ['py_0','py_1','py_2','py_late','again']:
        lines=(out/(f+'.txt')).read_text('utf8').splitlines()
        assert lines[-1]=='done',f
        for line in lines:
            if m:=re.search(r'^(\w+)\s+(\S+)\s+[\d.]+s (tests/.*?\.py): (.*)',line):
                rows[m[3]]=(m[1],m[4])
    total=collections.Counter()
    for key,(state,counts) in rows.items():
        assert state in ('ok','none'),(key,state,counts)
        total[state]+=1
        for n,name in re.findall(r'(\d+) (passed|skipped|xfailed|xpassed|failed|errors?)\b',counts):
            total[name]+=int(n)
    (out/'python-final.txt').write_text('\n'.join(f'{v[0]} {k} {v[1]}' for k,v in sorted(rows.items()))+'\n','utf8')
    return dict(total)
def stats(tag):
    checks=samples(tag)
    return dict(measurements=len(checks),overflow=sum(t['wide']>t['W'] for _,_,t in checks),
        cuts=sum(len(t['cut']) for _,_,t in checks),overlaps=sum(len(t['over']) for _,_,t in checks),
        small=sum(len(t['small']) for _,_,t in checks),messages=log(tag))
def grades():
    result={}
    for p in sorted((R/'data/evidence').glob('2026-12-2[34].jsonl')):
        counts=collections.Counter()
        for line in p.open('rb'):
            x=json.loads(line);counts['lines']+=1
            for leg in (x,x.get('other') or {}):
                read=leg.get('reading')
                if isinstance(read,list) and len(read)>3: counts[str(read[3])]+=1
        result[p.name]=dict(counts)
    return result
if __name__=='__main__':
    data={'python':py(),'grades':grades()}
    for tag in ['before','initial','after','extra','stability','cost','reverse']:
        if (D/tag).exists():data[tag]=stats(tag)
    if (D/'stability').exists():
        stability={k:v['js']['changes'] for k,v in get('stability').items() if k.endswith('_end')}
        data['visibility']=dict(cases=len(stability),lost=[k for k,l in stability.items() if not l or any(x[1][3:]!=[9,1,1,1,1,1] for x in l)],changed=[k for k,v in stability.items() if len(v)>1])
    if (D/'cost').exists():
        cost=get('cost')
        data['layoutMs']={name:[round(cost[name+'_r'+str(i)]['js'][0],1) for i in range(1,5)] for name in ['opt','noopt']}
    if (D/'reverse').exists():
        cost=get('reverse')
        data['reverseMs']={name:[round(cost[name+'_r'+str(i)]['js'][0],1) for i in range(1,5)] for name in ['opt','noopt']}
    if (out/'full.txt').exists():
        data['node']=dict(collections.Counter(l.split()[0] for l in (out/'full.txt').read_text('utf8').splitlines()))
    (out/'counts.json').write_text(json.dumps(data,indent=2,ensure_ascii=False),'utf8')
    print(json.dumps({k:v for k,v in data.items() if k in ('node','python','visibility','layoutMs','reverseMs','grades')}))