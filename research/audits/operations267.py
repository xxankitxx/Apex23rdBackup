"""Verify the actual file call clocks. No market, tape, or process access."""
from pathlib import Path
import json, math
from collections import defaultdict
from tails267 import names
from check260 import stats

root=Path(__file__).resolve().parents[2]/'docs/evidence267'
def load(k):
    return json.loads((root/(k+'.json')).read_bytes())

def report():
    groups=defaultdict(list)
    def take(group,name,i,k,x):
        io=x.get('io')
        if io is None:
            assert x['write'] in (None,0) and x['swap'] in (None,0), (name,i,k,x)
            return
        assert 0<io['bytes']<=1500000
        for field in ['open','data','close']:
            assert math.isfinite(io[field]) and io[field]>=0
        total=sum(io[j] for j in ('open','data','close'))
        # A deferred open happened before the handler. Count separately.
        assert total<=x['write']+.01,(name,i,k,total,x['write'])
        if 'prior' in io:
            assert group=='pipe' and k in ('before','after') and io['open']==0 and io['prior']>=0
        groups[group,k].append(dict(job=name,index=i,handler=x.get('ms',x.get('elapsed')),
            swap=x['swap'],callTotal=round(total,4),write=x['write'],**io))
    for name in names:
        for j,r in enumerate(load(name)['runs']):
            for x in r['rows'][10*r['hz']:]:
                assert bool(x['before']['io'])==bool(x['after']['io'])
                if x['after']['io']:
                    assert x['before']['io']['bytes']==x['after']['io']['bytes']
                for k in ('before','after'):
                    take('shared',name+'-'+str(j+1),x['i'],k,x[k])
    for name in ['isoFlat','isoRich','isoQuiet']:
        for j,r in enumerate(load(name)['runs']):
            for k in ('before','after'):
                for x in r[k]['rows'][10*r['hz']:]:
                    take('isolated',name+'-'+str(j+1),x['i'],k,x)
    for name in ['pipe','pipe-reverse']:
        for r in load(name):
            for i,x in enumerate(r['trace']):
                take('pipe',name,i,r['build'],x)
    result={}
    for (group,k),rows in groups.items():
        result.setdefault(group,{})
        top=lambda key:max(rows,key=lambda r:r[key])
        clock=['open','data','close','callTotal','write','swap','handler']
        prep=[x['prior'] for x in rows if 'prior' in x]
        result[group][k]=dict(writes=len(rows),ready=len(prep),backgroundOpen=stats(prep) if prep else None,
            clocks={v:stats(x[v] for x in rows) for v in clock},
            peaks={v:top(v) for v in clock},
            slow=[x for x in rows if max(x['write'],x['swap'])>40])
    assert min(result['pipe'][k]['ready'] for k in ('before','after'))>0
    for phase in ['shared','isolated','pipe']:
        d=result[phase]
        assert d['before']['writes']==d['after']['writes']
        if phase=='shared':assert d['before']['writes']==8446
        if phase=='isolated':assert d['before']['writes']==2226
    return result

def main(save=False):
    out=report()
    if save:(root/'file-calls.json').write_bytes((json.dumps(out,indent=1)+'\n').encode())
    else:assert load('file-calls')==out
    return out

if __name__=='__main__':
    import sys
    for mode,data in main('--save' in sys.argv).items():
        for side,rows in data.items():
            print(mode,side,rows['writes'],rows['ready'],
                  {k:v['max'] for k,v in rows['clocks'].items()})
