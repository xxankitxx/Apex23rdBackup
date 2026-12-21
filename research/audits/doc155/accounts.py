"""Reprice historical existing book outputs and matched cheaper-rule events. No new fills."""
from pathlib import Path
import mmap, re, sys, collections, csv, json, statistics
import orjson, psutil

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'doc151'))
import run
from run import score

BASE=run.BASE.parent/'doc150'
OUT=HERE/'screen'
PAPER=run.ROOT/'data/paper'
START=re.compile(rb'"(conductor(?:_[a-z0-9_]+)?|noise_brk)": \{"name": "\1",')
QUOTES={}
AGE=collections.Counter()

def events(t):
    # The worker dates a quote with o.age. Archived source books also record
    # this value in fill_ev. trade_age_in is exchange LTT and can be negative.
    buy=QUOTES.get((t['key'],t['t_in'])) or t.get('live_buy')
    age=(t.get('fill_ev') or {}).get('print_age_s')
    if buy is not None and age is not None and buy.get('age') is not None:
        assert abs(buy['age']-age)<.00051
        AGE['crosschecks']+=1
    if buy is None:
        buy={'age':age if age is not None and 0<=age<5 else None}
        AGE['source_print_age']+=1
    return buy,t.get('live_sell')

def read(p):
    with p.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as blob:
        for m in START.finditer(blob):
            name=m.group(1).decode()
            start=m.start()+len(name)+4
            length=262144
            while True:
                try:
                    b=json.JSONDecoder().raw_decode(blob[start:start+length].decode('utf8','ignore'))[0]
                    break
                except json.JSONDecodeError:
                    length*=2
                    if length>16777216: raise
            assert b['name']==name
            yield name,b

def price(ts,until=None):
    closed=[x for x in ts if until is None or x['t_out']<=until]
    cash=score.CASH
    w=l=0
    issue=''
    for t in closed:
        if t.get('adjustment'):
            issue='adjustment'; break
        val,issue=score.simulate(t,cash,'touch',events(t))
        if not val:break
        cash=val['capital']
        w+=int(val['pnl']>0)
        l+=int(val['pnl']<0)
    return dict(n=len(closed),net=cash-score.CASH if not issue else None,issue=issue,w=w,l=l)

def summarize(s):
    vals=[x['net'] for x in s if x['net'] is not None]
    running=high=dd=0
    for v in vals:
        running+=v
        high=max(high,running)
        dd=max(dd,high-running)
    return dict(days=len(vals),wins=sum(v>0 for v in vals),losses=sum(v<0 for v in vals),
                total=round(sum(vals),2),median=round(statistics.median(vals),2) if vals else None,
                trades=sum(x['n'] for x in s if x['net'] is not None),losers=sum(x['l'] for x in s if x['net'] is not None),
                worst=round(min(vals),2) if vals else None,drawdown=round(dd,2))

def veto(day,paper,champ,brk,cutoff):
    for event in map(orjson.loads,(paper/('conductor_'+day+'.jsonl')).read_bytes().splitlines()):
        if event.get('event')!='summit' or 'Breakout back into a contract' not in (event.get('why') or ''):continue
        t0=event['t']
        if t0>cutoff: continue
        matches=[t for t in brk if t['trigger_t']==t0 and t['key']==event['key']]
        result=dict(day=day,at=event['time'],key=event['key'],sale=event['last_sale'],price=event['price'],matching=len(matches))
        if len(matches)==1 and matches[0]['t_out']<=cutoff:
            t=matches[0]
            start=price(champ,t0)
            missed=[x for x in champ if t0<=x['t_in']<=t['t_out']]
            # Price the whole subsequent overlapping trades at their original
            # exits. This is a local contrast only. No subsequent admission is assumed.
            stop=price(champ,max([x['t_out'] for x in missed]+[t0]))
            if not start['issue'] and not stop['issue']:
                fill,err=score.simulate(t,score.CASH+start['net'],'touch',events(t))
                result.update(entry=t['time_in'],exit=t['time_out'],ret=t['ret_pct'],issue=err,overlapping=len(missed))
                if fill:
                    previous=stop['net']-start['net']
                    result.update(source_net=round(fill['pnl'],2),overlap_net=round(previous,2),delta=round(fill['pnl']-previous,2))
        yield result

def main():
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    score.OUT=OUT
    ref_file=HERE.parent/'doc150/results/daily.csv'
    assert score.sha(ref_file)==score.data(ref_file.parent/'verification.json')['files']['daily.csv']
    with ref_file.open(encoding='utf-8-sig') as f:
        ref={x['day']:x for x in csv.DictReader(f) if x['account']=='conductor' and x['status']=='scored'}
    assert len(ref)==41
    days=collections.defaultdict(list)
    blocked=[]
    for day in sorted([*ref,run.ASOF]):
        if day==run.ASOF:
            paper=PAPER
        else:
            folders=[f.parent for f in BASE.glob(day+'_*/run.json') if score.data(f)['status']=='complete']
            assert len(folders)==1
            paper=folders[0]/'paper'
        QUOTES.clear()
        if day!=run.ASOF:
            for e in map(orjson.loads,(paper.parent/'depth.jsonl').read_bytes().splitlines()):
                if e.get('kind')=='buy' and e.get('key') and e['tin']==e['t']:
                    QUOTES[e['key'],e['tin']]=e
        partial={}
        for name,b in read(paper/(day+'.json')):
            if name in ('noise_brk','conductor'):partial[name]=b['trades']
            if day==run.ASOF or name=='noise_brk': continue
            z=price(b['trades'])
            if b['pos']:z.update(net=None,issue='open')
            if name=='conductor':
                assert z['net'] is not None and abs(z['net']-float(ref[day]['touch']))<.02,(day,z)
            days[name].append(dict(day=day,name=name,**z))
        cutoff=partial['conductor'][2]['t_out'] if day==run.ASOF else float('inf')
        blocked.extend(veto(day,paper,partial['conductor'],partial['noise_brk'],cutoff))
    summary=[dict(name=k,**summarize(v)) for k,v in days.items()]
    summary.sort(key=lambda x:x['total'],reverse=True)
    score.save('archived_accounts',summary)
    subset=['conductor','conductor_m','conductor_sl','conductor_wp60','conductor_rg','conductor_fd','conductor_s17']
    eligible=set.intersection(*({x['day'] for x in days[n] if x['net'] is not None} for n in subset))
    score.save('common_accounts',[dict(name=n,**summarize([r for r in days[n] if r['day'] in eligible])) for n in subset])
    score.save('archived_daily',[x for s in days.values() for x in s])
    score.save('cheaper',blocked)
    print('archived accounts',len(summary),'with full coverage',sum(x['days']==41 for x in summary))
    print('block events',len(blocked),'matched',sum('delta' in z for z in blocked))
    print(AGE)

if __name__=='__main__':
    main()
