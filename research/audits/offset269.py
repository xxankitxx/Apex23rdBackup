"""Verify the three deliberately staggered real-clock control experiments."""
from verify269 import read,load,OUT,OLD,stats,events,COUNTERS
from statistics import median
import json, argparse

def inspect(name):
    manifest=load('offset-jobs')[name]
    epoch=load('clock-origin')['epoch']
    assert manifest['status']=='done' and manifest['id']==name
    assert manifest['command']==['node','tests/offset269.cjs','$env:APEX_ORIG',name]
    runs=load(name)
    def start(r):return int(r['sentNs'])/1e6
    def end(r):return int(r['endNs'])/1e6
    previous=read(OLD,'clock-reverse' if name=='offsetBA' else 'clock')
    result={}
    for run,old in zip(runs,previous,strict=True):
        trace=run['trace']
        assert len(trace)==run['sent']==run['accepted']==211
        assert run['build']==old['build'] and run['streams']==8 and run['fills']==old['fills']
        assert len(run['fills'])==6 and all(r[1:]==[1,975] for r in run['fills'])
        assert run['journalRows']==old['journalRows'] and run['health']['sequence']==422
        assert all(run['health'][k]==0 for k in COUNTERS)
        for i,(t,other) in enumerate(zip(trace,old['trace'],strict=True)):
            assert t['seq']==2*i+2 and t['image'] and t['appends']==other['appends']
            assert (t['io'] or {}).get('bytes')==(other['io'] or {}).get('bytes')
            assert manifest['started']<=epoch+start(t)/1000<=epoch+end(t)/1000<=manifest['ended']
            s,r,e,w=[int(t[k+'Ns']) for k in ['sent','received','end','ready']]
            assert s<=r<=e and w>=s and (r-s)/1e6==t['inboundMs'] and (e-s)/1e6==t['completeMs']
            assert (w-s)/1e6==t['producerWaitMs']
        result[run['build']]=events([trace],True)
    first,last=[run['trace'] for run in runs]
    separation=[start(y)-start(x) for x,y in zip(first,last,strict=True)]
    combined=sorted(first+last,key=start)
    intervals=[start(y)-end(x) for x,y in zip(combined,combined[1:])]
    result['clock']=dict(minGap=min(intervals),overlaps=sum(i<0 for i in intervals),
                         first=runs[0]['build'],separation=stats(separation))
    arms={r['build']:r['trace'] for r in runs}
    delta=[a['completeMs']-b['completeMs'] for a,b in zip(arms['after'],arms['before'],strict=True)]
    result['paired']=dict(faster=sum(x<0 for x in delta),medianDelta=median(delta))
    return result

def report():
    rows={key:inspect(key) for key in ('offsetAB','offsetBA','offsetAA')}
    rows['pooled']={side:events([next(r['trace'] for r in load(k) if r['build']==side)
        for k in ('offsetAB','offsetBA')],True) for side in ['before','after']}
    return rows

if __name__=='__main__':
    if not __debug__:raise SystemExit('Run with assertions enabled.')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--save',action='store_true')
    data=report()
    if p.parse_args().save:
        (OUT/'offset-results.json').write_bytes((json.dumps(data,indent=1,allow_nan=False)+'\n').encode())
    else:
        assert load('offset-results')==data
    print('Matched 1,266 generated updates in two offset comparisons and one same-source control.')
