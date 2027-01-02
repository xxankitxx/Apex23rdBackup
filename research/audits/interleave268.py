"""Paired independent V8 heaps, interleaved with no overlapping handlers."""
from collections import defaultdict
import statistics
from check260 import stats

SIDES = ('before','after')

def blocks(folder):
    """Separate workers launched one after the other, no per-call interleaving.

    Limit machine counters to whole sample intervals inside each warm arm.
    A host sample is not an individual worker's CPU frequency.
    """
    import json
    def raw(key):
        return json.loads((folder/(key+'.json')).read_bytes())
    out={}
    for name in ('isoRich','isoQuiet','isoRepeat','isoFlat','isoRepeatFlat'):
        host=raw('host-'+name)
        assert host['status']==0
        for number,r in enumerate(raw(name)['runs'],1):
            t={'first':SIDES[r['reverse']],'hz':r['hz']}
            for side in SIDES:
                rows=r[side]['rows'][10*r['hz']:]
                assert len(rows)==222*r['hz']
                samples=[x for x in host['rows'] if rows[0]['at']<=x['start'] and x['end']<=rows[-1]['at']]
                t[side]={'samples':len(samples),'elapsed':stats(y['elapsed'] for y in rows)}
                for key in ('actual_mhz','queue','busy_pct','disk_ms','limit_pct'):
                    v=[x[key] for x in samples if x.get(key) is not None]
                    t[side][key]=statistics.median(v) if v else None
            out[name+str(number)]=t
    return out

def summarize(pairs):
    def part(s):
        return dict(elapsed=stats(x[s]['elapsed'] for x in pairs),
                    probeUs=stats(x[s]['pre'] for x in pairs),
                    gc=sum(x[s]['gc']>0 for x in pairs))
    # Use one fixed cutoff for both sides. A difference of percentiles alone
    # hides whether the same publications were responsible for both tails.
    cutoff=stats(x['before']['elapsed'] for x in pairs)['p99']
    masks=[int(x['before']['elapsed']>cutoff)+2*int(x['after']['elapsed']>cutoff) for x in pairs]
    stages={}
    for stage in ('parse','calc','scores','books','learn','sample','row','snapshot','serialize','write','swap'):
        values=[(x['before'][stage],x['after'][stage]) for x in pairs
                if all(x[s].get(stage) is not None for s in SIDES)]
        if values:
            a,b=zip(*values)
            stages[stage]=dict(before=stats(a),after=stats(b),
                  medianDelta=round(statistics.median(y-x for x,y in values),5))
    return dict(before=part('before'),after=part('after'),
                crossing=dict(cutoff=cutoff,beforeOnly=masks.count(1),afterOnly=masks.count(2),both=masks.count(3)),
                stages=stages,
                medianDelta=round(statistics.median(x['after']['elapsed']-x['before']['elapsed'] for x in pairs),5),
                faster=sum(x['after']['elapsed']<x['before']['elapsed'] for x in pairs))


def verify(load,host,*,same_candidate=False):
    expected=load('concurrent')['runs'][0]['methods']
    results={}
    for name in ('sameIndependent','alt2','alt4','alt5'):
        trials=load(name)
        h=host(name)
        job,=[r for r in load('workloads') if r['name']==name]
        assert [r['spec'] for r in trials['runs']]==[x for x in job['command'] if '@' in x]
        assert trials['flags']==['--max-old-space-size=96','--max-semi-space-size=16','--no-lazy']
        groups=defaultdict(list)
        assert sorted(r['reverse'] for r in trials['runs'])==[0,1]
        previous=h[0]['start']
        assert len({(r['before']['hash'],r['before']['snapshotHash']) for r in trials['runs']})==1
        for trial,r in enumerate(trials['runs']):
            assert r['interleaved'] and r['width']==150
            hz=r['hz']
            parts=r['spec'].removesuffix('r').split('@')
            assert (int(parts[0]),int(parts[1]),int(parts[2]) if len(parts)>2 else 0)==(150,hz,r['reverse'])
            for field in ('accepted','changes','held','ledger','hash','snapshotHash'):
                assert r['before'][field]==r['after'][field]
            if hz in (2,5):
                ref=load('isoFlat' if hz==5 else 'isoQuiet')['runs']
                for field in ('hash','snapshotHash'):
                    match,={q['before'][field] for q in ref if q['hz']==hz}
                    assert r['before'][field]==match
            for idx,k in enumerate(SIDES):
                arm=r[k]
                assert arm['spec']==r['spec'] and arm['build']==k
                assert arm['methods']==[expected[0 if name=='sameIndependent' else (1 if same_candidate else idx)]]
                assert arm['accepted']==len(arm['rows'])==232*hz
            for i,(x,y) in enumerate(zip(r['before']['rows'],r['after']['rows'])):
                assert x['i']==y['i']==i
                assert (x['io'] or {}).get('bytes')==(y['io'] or {}).get('bytes')
                order=((i+(i//hz if hz%2==0 else 0))&1)^r['reverse']
                first,second=(y,x) if order else (x,y)
                for t in (first,second):
                    assert previous<=t['at'] and t['elapsed']>0 and 0<=t['gc']<=t['elapsed']
                    previous=t['at']+t['pre']/1000+t['elapsed']
                    assert previous<=h[-1]['end']
                if i<10*hz:continue
                phase='pre' if i<40*hz else 'buy' if i==40*hz else 'held' if i<130*hz else 'sale' if i==130*hz else 'post'
                pair={'before':x,'after':y}
                for category in ('all',phase,SIDES[order]+'First','writing' if x['io'] else 'noWrite','trial'+str(trial+1)):
                    groups[category].append(pair)
                if x['gc']==y['gc']==0:groups['noObservedCollection'].append(pair)
        assert len(groups['beforeFirst'])==len(groups['afterFirst'])==222*hz
        results[name]={k:summarize(v) for k,v in groups.items()}
    return results
