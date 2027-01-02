"""Sensitivity of generated 150-option observer timings. No engine or recorded trading dates."""
import argparse
import json
from statistics import median
from collections import Counter
from attribution269 import stats, phase
from verify269 import OUT, load, SIDES

FIELDS=('elapsed','parse','files','calc','sample','row','snapshot','scores','books','serialize','write','swap')

def metrics(series):
    before,after=zip(*series,strict=True)
    a,b=stats(before),stats(after)
    def at(v,c):return sum(x>c for x in v)
    return dict(n=len(series),before=a,after=b,medianDiff=round(median(y-x for x,y in series),6),
                faster=sum(y<x for x,y in series),aboveControl=[at(v,a['p99']) for v in (before,after)])

def data(r):
    return list(zip(*(r[s]['rows'][10*r['hz']:] for s in SIDES),strict=True))

def recurrence(runs):
    # A "trial" is one pair of workers at one cadence. Phases and branches
    # at a given input must align before assessing any recurring slowdown.
    hz,={r['hz'] for r in runs}
    assert len({r[k]['snapshotHash'] for k in SIDES for r in runs})==1
    assert len({r[k]['hash'] for k in SIDES for r in runs})==1
    inputs=[data(r) for r in runs]
    assert all(len(trial)==222*hz for trial in inputs)
    allpairs=sum(inputs,[])
    result={'trials':len(runs),'fields':{}}
    for field in FIELDS:
        same=[]
        for index in zip(*inputs,strict=True):
            assert len({q['i'] for pair in index for q in pair})==1
            if all(q[field] is None for pair in index for q in pair):continue
            assert all(q[field] is not None for pair in index for q in pair)
            deltas=[y[field]-x[field] for x,y in index]
            same.append((min(deltas),index[0][0]['i']))
        if not same:continue
        values=metrics([(x[field],y[field]) for x,y in allpairs if x[field] is not None])
        worst,i=max(same)
        result['fields'][field]=dict(values,indices=len(same),slowerEach=sum(minimum>0 for minimum,i in same),
            msSlowerEach=sum(minimum>=1 for minimum,i in same),worstFloor=round(worst,6),input=i,phase=phase(i,hz))
    return result

def single(r,trace):
    pairs=data(r)
    result={'spec':r['spec'],'elapsed':metrics([(x['elapsed'],y['elapsed']) for x,y in pairs])}
    for side in SIDES:
        rows=r[side]['rows'][10*r['hz']:]
        first,last=rows[0]['at'],rows[-1]['at']+rows[-1]['elapsed']
        host=[s for s in trace if first<=s['start']<s['end']<=last]
        assert host
        def mid(key):return round(median(s[key] for s in host if s.get(key) is not None),4)
        result[side]=dict(hostMHz=mid('actual_mhz'),busy=mid('busy_pct'),limit=mid('limit_pct'),
            probeUs=median(row['pre'] for row in rows),observedGc=sum(row['gc']>0 for row in rows),
            writing=stats(row['elapsed'] for row in rows if row['io']),
            phaseCounts=Counter(phase(t['i'],r['hz']) for t in rows if t['elapsed']>result['elapsed']['before']['p99']))
    return result

def report():
    controls=('sameIndependent','image5Control','alt2Control')
    by_group={}
    registry={}
    for job in load('jobs')+load('extra'):
        k=job['name']
        if not k.startswith(('alt','image','iso','same')):continue
        runs=load(k)['runs']
        trace=load('host-'+k)['rows']
        registry[k]=[single(r,trace) for r in runs]
        if k in controls:continue
        route='alternating' if runs[0].get('interleaved') else 'sequential'
        image='prepared' if runs[0]['before']['image'] else 'ordinary'
        for r in runs:
            hz=str(r['hz'])+'Hz'
            for label in ('all',route,route+'-'+image):
                by_group.setdefault(hz+'-'+label,[]).append(r)
    return dict(groups={k:recurrence(v) for k,v in by_group.items()},trials=registry)

if __name__=='__main__':
    if not __debug__:raise SystemExit('Run with assertions enabled.')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--save',action='store_true')
    args=p.parse_args()
    result=report()
    if args.save:
        (OUT/'sensitivity.json').write_bytes((json.dumps(result,indent=1,allow_nan=False)+'\n').encode())
    else:
        assert result==load('sensitivity')
    print('Checked',len(result['trials']),'groups and',sum(len(v) for v in result['trials'].values()),'worker pairs.')
