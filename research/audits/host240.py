"""Summary only of existing Windows and engine performance logs. No state or market inputs."""
from pathlib import Path
import json
import sys
from statistics import median

LOG=Path(__file__).resolve().parents[2]/'data/logs'


def rows(source,day):
    with (LOG/f'{source}_{day}.jsonl').open(encoding='utf8') as f:
        return {r['monotonic_minute']:r for r in map(json.loads,f)
                if source=='perf' or '09:15'<=r['first_ist'][11:16]<'15:30'}


def med(xs):
    a=[x for x in xs if x is not None]
    return round(median(a),3) if a else None


def analyse(day):
    host=rows('host_perf',day)
    engine=rows('perf',day)
    groups={'below600':[],'600to1199':[],'1200plus':[]}
    periods=[]
    for k,r in sorted(host.items()):
        x=r['metrics']['actual_mhz']['median']
        if x is None:continue
        if x<600:
            if not periods or k!=periods[-1][-1]+1:periods.append([])
            periods[-1].append(k)
        groups['below600' if x<600 else '600to1199' if x<1200 else '1200plus'].append(k)
    def roll(keys):
        def metric(k,name):
            return host[k]['metrics'].get(name,{}).get('median')
        return dict(minutes=len(keys), ac=sum(host[k]['power']['ac'] for k in keys),
                    battery=sum(host[k]['power']['battery'] for k in keys),
                    unknown=sum(host[k]['power']['unknown'] for k in keys),
                    medianOfMinuteMedians={name:med(metric(k,name) for k in keys) for name in
                                           ['actual_mhz','perf_pct','limit_pct','busy_pct','queue','available_mb',
                                            'pages_input_s','disk_ms']},
                    medianWorkProxy=med(metric(k,'busy_pct')*metric(k,'perf_pct')/100 for k in keys
                                        if metric(k,'busy_pct') is not None and metric(k,'perf_pct') is not None),
                    windowsAtFullLimit=sum(metric(k,'limit_pct')==100 for k in keys),
                    medianEnginePublishP95=med(engine[k].get('publication',{}).get('p95_ms') for k in keys if k in engine),
                    medianEngineLoopP95=med(engine[k]['p95'] for k in keys if k in engine))
    return dict(day=day,total=len(host),bands={k:roll(g) for k,g in groups.items()},
                longSpans=[dict(start=host[g[0]]['first_ist'],end=host[g[-1]]['last_ist'],**roll(g))
                           for g in periods if len(g)>=30])


if __name__=='__main__':
    a=[analyse('2026-12-'+s) for s in ('23','24','28','29')]
    Path(sys.argv[1]).write_text(json.dumps(a,indent=2)+'\n',encoding='utf8')
    for d in a:print(d['day'],d['total'],d['bands']['below600']['minutes'])
