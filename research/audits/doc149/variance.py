"""18 December spot sampling test on raw received Nifty 50 packets, independent of trading."""
from score import BASE, ROOT, data, save
import gzip,statistics as s,math,bisect,orjson
def main():
    day='2026-12-18'
    probe=next((BASE/'trace').glob(day+"*/engine.json")).parent
    run=next(BASE.glob(day+'*/engine.json')).parent
    assert (probe/'depth.jsonl').read_bytes()==(run/'depth.jsonl').read_bytes()
    gate=[orjson.loads(row) for row in (probe/'choice.jsonl').read_bytes().splitlines() if b'"gamma":' in row]
    live=orjson.loads((ROOT/'data/paper'/f'{day}.json').read_bytes())["apex_edge"]["trades"]
    quotes=[]
    with gzip.open(ROOT/'data/ticks'/f'{day}.jsonl.gz','rb') as feed:
        for line in feed:
            if b'4.1!NIFTY 50"' not in line:
                continue
            event=orjson.loads(line)
            if event.get('k')!='p' or event['d'][0]!='4.1!NIFTY 50':
                continue
            x=float(event['d'][2])
            if x>0:
                quotes.append((event['t'],x))
    stamps=[t for t,_ in quotes]
    assert stamps==sorted(stamps)
    def spot(ns):
        n=bisect.bisect_right(stamps,ns)-1
        if n<0 or ns-stamps[n]>5e9:
            return None
        return quotes[n][1]
    detail=[]
    summary=[]
    for g in gate:
        t=min(live,key=lambda t:abs(t['trigger_t']-g['t']))
        assert t['key']==g['strike'] and abs(t['trigger_t']-g['t'])<10
        w=t['weather_trig']
        multiplier=.5*g['gamma']/abs(g['theta_min'])
        for kind,at in [('live',t['trigger_t']),('replay',g['t'])]:
            # end on the last complete IST second before the decision
            sec=math.floor(at)
            x=[spot((sec-i)*10**9) for i in range(1801)]
            ret=[(x[i]-x[i+60])**2 if x[i] is not None and x[i+60] is not None else None for i in range(1741)]
            scores=[]
            for offset in range(60):
                rr=[v for v in ret[offset::60] if v is not None]
                assert len(rr)>=25
                value=multiplier*s.mean(rr)
                scores.append(value)
                detail.append(dict(trigger=t['trigger_time'],observation=kind,sec=sec,offset=offset,returns=len(rr),
                                  variance=s.mean(rr),ratio=value,admit=value>=.5))
            rr=[v for v in ret if v is not None]
            summary.append(dict(trigger=t['trigger_time'],observation=kind,at=at,contract=g['strike'],
                gamma=g['gamma'],theta_min=g['theta_min'],engine_variance=w['e_v_min30'] if kind=='live' else g['variance'],
                engine_ratio=(.5*w['gamma']*w['e_v_min30']/abs(w['theta_min']) if kind=='live' else multiplier*g['variance']),
                minimum=min(scores),maximum=max(scores),median=s.median(scores),pass_count=sum(x>=.5 for x in scores),
                pooled_ratio=s.mean(rr)*multiplier,pairs=len(rr)))
    save('variance_offsets',detail)
    save('variance',summary)
    for r in summary:
        print(r['trigger'],r['observation'],r['pass_count'],*[round(r[k],4) for k in ('engine_ratio','minimum','maximum','pooled_ratio')])
if __name__=="__main__":
    main()
