"""Screen a fixed pattern against the earlier audited trades. No replacement signals imputed."""
import csv, json, mmap, os, sys, psutil
from pathlib import Path
from collections import Counter, defaultdict
import orjson

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'doc151'))
import run, report151, live
from run import score

DATA=HERE.parents[2]/"data"
PREVIOUS=DATA/'replay/batch/doc150'
OUT=HERE/'screen'


def book(p):
    with p.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as a:
        prefix=b'"conductor": '
        at=a.find(prefix+b'{"name": "conductor",')
        assert at>=0
        start=at+len(prefix)
        size=524288
        while size<128*1024*1024:
            try:
                return json.JSONDecoder().raw_decode(a[start:start+size].decode("utf8",errors="ignore"))[0]
            except json.JSONDecodeError:
                size*=2
        raise ValueError(p)


def agg(rows):
    return dict(n=len(rows),days=len({x['day'] for x in rows}),wins=sum(x['net']>0 for x in rows),
                losses=sum(x['net']<0 for x in rows),runners=sum(x['runner'] for x in rows),
                stalls=sum(x['stall'] for x in rows),net=round(sum(x['net'] for x in rows),2))


def main():
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    OUT.mkdir(exist_ok=True)
    score.OUT=OUT
    _,ref=report151.benchmark()
    rows=[]
    for day in sorted({r['day'] for r in ref.values()}):
        candidates=[p for p in PREVIOUS.glob(day+'_*/run.json') if orjson.loads(p.read_bytes()).get('status')=='complete']
        assert len(candidates)==1
        b=book(candidates[0].parent/'paper'/(day+'.json'))
        for t in b['trades']:
            key=(day,t["key"],float(t["t_in"]))
            r=ref[key]
            assert t['src']==r['source'] and t['entry']==float(r['entry']) and t['exit']==float(r['exit'])
            w=t.get('weather_trig') or {}
            fields=['fmv60','wmove60','wmove10','bn60','fn60','prem_chg1_pct','prem_chg5_pct','opp_prem_chg1_pct']
            x={k:w.get(k) for k in fields}
            peers=[x[k] for k in ('wmove60','bn60','fn60')]
            opposing=sum(v is not None and v<0 for v in peers)
            present=all(x[k] is not None for k in fields if k not in ('bn60','fn60'))
            conflict=bool(present and x['fmv60']<0 and x['wmove60']<0 and x['prem_chg1_pct']<0
                          and x['prem_chg5_pct']<0 and x['opp_prem_chg1_pct']>0)
            rows.append(dict(day=day,key=t['key'],t_in=t['time_in'],source=t['src'],net=float(r['touch_pnl']),
                             peak=float(r['peak_pct']),runner=report151.runner(r),stall=report151.stalled(r),
                             opposing=opposing,available=present,conflict=conflict,
                             bounce=bool(conflict and x['wmove10']>0),**x))
    assert len(rows)==len(ref)==237
    score.save('archived_trades',rows)
    groups=[]
    for source in ('all','ts_c20_9y','noise_brk','spot_orb45','apex_edge','spot_pb45'):
        s=[t for t in rows if source=='all' or t['source']==source]
        for name,match in [('all',lambda x:True),('complete_fields',lambda x:x['available']),
                           ('against_2plus',lambda x:x['opposing']>=2),('against_3',lambda x:x['opposing']==3),
                           ('weak_1m_5m',lambda x:x['conflict']),('bounce',lambda x:x['bounce']),
                           ('10_to_18',lambda x:10<=x['peak']<18)]:
            sel=[x for x in s if match(x)]
            groups.append(dict(source=source,group=name,**agg(sel)))
    score.save('historical',groups)
    print([g for g in groups if g['source'] in ('all','ts_c20_9y') and g['group'] in ('weak_1m_5m','bounce')])
    paper=DATA/'paper/2026-12-21.json'
    b=orjson.loads(paper.read_bytes())
    until=b['conductor']['trades'][2]['t_out']
    results=[]
    for name,tb in b.items():
        ts=[t for t in tb['trades'] if t['t_out']<=until]
        if not ts: continue
        cash=score.CASH
        wins=losses=0
        issue=''
        for t in ts:
            if t.get('adjustment'):
                issue='adjustment'
                break
            buy=t.get('live_buy') or {'age':(t.get('fill_ev') or {}).get('print_age_s')}
            z,issue=score.simulate(t,cash,'touch',(buy,t.get('live_sell')))
            if not z: break
            cash=z['capital']
            wins+=z['pnl']>0
            losses+=z['pnl']<0
        results.append(dict(name=name,account=bool(tb['p'].get('conductor')),n=len(ts),gross=round(sum(t['pnl_rs'] for t in ts),2),
                            issue=issue,wins=wins if not issue else None,losses=losses if not issue else None,
                            net=round(cash-score.CASH,2) if not issue else None))
    results.sort(key=lambda r:r['net'] if r['net'] is not None else -1e9,reverse=True)
    score.save('closed_through_103146',results)
    print(len(results),Counter('unpriced' if t['issue'] else 'positive' if t['net']>0 else 'nonpositive' for t in results))


if __name__=='__main__':
    main()
