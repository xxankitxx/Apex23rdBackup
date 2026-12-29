"""Summarise existing 29 Dec performance counters and trade flags only.
No engine calls, quote reconstruction, model evaluation, or market replay.
"""
from collections import Counter,defaultdict
from datetime import datetime,timedelta,timezone
from pathlib import Path
from math import ceil
import json
import re
import sys

DATA=Path(__file__).resolve().parents[2]/'data'
DAY='2026-12-29'
IST=timezone(timedelta(hours=5,minutes=30))


def ist(t):
    return datetime.fromtimestamp(t,IST).strftime('%H:%M:%S.%f')[:12]


def stats(v):
    a=sorted(v)
    if not a:
        return {'n':0}
    return dict(n=len(a),p50=a[ceil(len(a)*.5)-1],p95=a[ceil(len(a)*.95)-1],
                p99=a[ceil(len(a)*.99)-1],peak=a[-1])


def by_minute(kind):
    with (DATA/'logs'/f'{kind}_{DAY}.jsonl').open(encoding='utf8') as fh:
        return {r['monotonic_minute']:r for r in map(json.loads,fh)}


def analyse():
    # Report the clock at the handler, not the later UI paint.
    host=by_minute('host_perf')
    engine=by_minute('perf')
    periods={k:(datetime.fromisoformat(r['first_ist']).timestamp(),
                datetime.fromisoformat(r['last_ist']).timestamp()) for k,r in host.items()}
    # Use only observed intervals, never bridge missing samples between minutes.
    slow=[]
    totals=Counter()
    for line in (DATA/'evidence/worker.log').read_text(encoding='utf8').splitlines():
        if not line.startswith(DAY):continue
        m=re.search(r'observer slow publication (\d+) ms .*?sequence (\d+)',line)
        if not m:continue
        end=datetime.fromisoformat(line[:23]).replace(tzinfo=IST).timestamp()
        n,seq=map(int,m.groups())
        k=next((k for k,(start,stop) in periods.items() if start<=end<=stop),None)
        phases={name:int(ms) for name,ms in re.findall(r'(parse|files|calc|sample|row|snapshot) (\d+)',line)}
        totals[max(phases,key=phases.get) if phases else 'unknown']+=1
        extra=re.search(r'(\d+) more not listed',line)
        slow.append(dict(time=ist(end),ms=n,seq=seq,phases=phases,other=int(extra[1]) if extra else 0,
                         minute=k,medianMHz=round(host[k]['metrics']['actual_mhz']['median']) if k is not None else None))
    events={x['seq']:x for x in slow}
    delays=defaultdict(list)
    held={}
    builds=Counter()
    minuteRows=defaultdict(list)
    limits=Counter()
    first=None
    with (DATA/'evidence'/f'{DAY}.jsonl').open('rb') as stream:
        for line in stream:
            r=json.loads(line)
            if not ('received' in r and 'trade' in r):continue
            t=r['at']
            if not '09:15'<=ist(t)[:5]<'15:30':continue
            if first is None:first=t
            name='held' if r['trade'] else 'flat'
            delay=round(1000*(r['received']-t),3)
            builds[r['scoreBuild']]+=1
            delays[name].append(delay)
            if name=='held':
                t0=r['trade'][1]
                z=held.setdefault(t0,dict(fill=ist(t0),first=ist(t),delays=[],seq=[],
                                           initialGaps=r['gaps'],initialAgeRejected=r['ageRejected']))
                z['gapIncrease']=r['gaps']-z['initialGaps']
                z['ageRejectedIncrease']=r['ageRejected']-z['initialAgeRejected']
                if not z['delays'] or delay>z['peakMs']:
                    z.update(peakMs=delay,peakAt=ist(t),peakReceived=ist(r['received']))
                z['last']=ist(t)
                z['delays'].append(delay)
                z['seq'].append(r['sequence'])
            if r['sequence'] in events:
                events[r['sequence']]['receivedAs']=name
            for key in ['gaps','ageRejected','seqResets','reordered','inputRejected','detailFailures','snapshotFailures']:
                limits[key]=max(limits[key],r.get(key,0))
            for key in ['dropped','backlog','packetErrors']:
                limits[key]=max(limits[key],(r.get('recorder') or {}).get(key,0) or 0)
            minuteRows[int(t)].append(delay)
    assert first
    trades=[]
    for t,z in sorted(held.items()):
        v=z.pop('delays')
        seq=z.pop('seq')
        z.update(delaysMs=stats(v),firstSeq=seq[0],lastSeq=seq[-1],peakSeq=seq[v.index(max(v))])
        trades.append(z)
    # Coarse, descriptive bins. The CPU measure is a sampled host aggregate.
    bins={}
    for name,lo,hi in [('under600',0,600),('600to1199',600,1200),('1200plus',1200,float('inf'))]:
        keys=[k for k,(a,b) in periods.items() if '09:15'<=ist(a)[:5]<'15:30' and
              lo<=host[k]['metrics']['actual_mhz']['median']<hi]
        vals=[v for k in keys for t in range(ceil(periods[k][0]),int(periods[k][1])+1) for v in minuteRows[t]]
        pub=[engine[k]['publication']['p95_ms'] for k in keys if k in engine and engine[k].get('publication',{}).get('p95_ms') is not None]
        bins[name]=dict(minutes=len(keys),deliveryMs=stats(vals),engineMinutePublicationP95Ms=stats(pub),
                        slowHandlerEnds=sum(row['minute'] in keys for row in slow))
    return dict(day=DAY,sourceBuild=builds,limits=limits,delaysMs={k:stats(v) for k,v in delays.items()},
                trades=trades,largestPhase=totals,host=bins,slow=slow)


if __name__=='__main__':
    data=analyse()
    Path(sys.argv[1]).write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
    print('Trade intervals',len(data['trades']),'logged pauses',len(data['slow']))
