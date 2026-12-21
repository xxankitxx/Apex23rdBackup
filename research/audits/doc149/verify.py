"""Independent raw-data and Decimal checks. Run after report.py."""
from pathlib import Path
import csv, json, hashlib, collections, decimal, sys
from decimal import Decimal as D

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
BASE=ROOT/"data/replay/batch/doc149"
OUT=HERE/"results"
def read(n):
    with (OUT/(n+'.csv')).open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))
def load(p):
    return json.loads(p.read_bytes())
def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
def service(q,amt):
    return (D(20)*((q+3509)//3510)+amt*D('0.0003563'))*D('1.18')
def available(q,levels):
    remaining=q
    cost=D(0)
    for px,qty in levels:
        take=min(remaining,qty)
        remaining-=take
        cost+=D(str(px))*take
        if not remaining:
            return cost
    return None
def match(a,b):
    assert abs(D(str(a))-D(str(b)))<D('0.001'),(a,b)
def main():
    manifest=load(BASE/'frozen.json')
    for k,h in manifest["files"].items():
        assert digest(BASE/k)==h,k
    assert digest(HERE/'worker.py')==digest(BASE/'code/worker.py')
    runs=read("runs")
    days={r['day'] for r in runs}
    assert len(days)==len(runs)
    if '--partial' not in sys.argv:
        assert days==set(load(BASE/'coverage.json')['days'])
    daily={(x['day'],x['account']):x for x in read('daily')}
    orders=read('trades')
    ledger={(x['day'],x['account'],int(x['n'])):x for x in orders}
    assert len(orders)==len(ledger)
    count=collections.Counter()
    for run in runs:
        d=run['day']
        p=BASE/run['run_dir']
        m=load(p/'run.json')
        assert m['status']=='complete' and m['day']==d
        assert digest(p/'depth.jsonl')==run['depth_hash']
        assert digest(p/'paper'/(d+'.json'))==run['engine_hash']
        assert run['worker_hash']==digest(BASE/'code/worker.py')
        for n,h in m['parts'].items():
            assert digest(ROOT/'data/ticks'/n)==h
            count['verified parts']+=1
        a=load(p/'paper'/(d+'.json'))
        events={(e['book'],e['tin'],e['kind']):e for e in map(json.loads,(p/'depth.jsonl').read_bytes().splitlines())}
        for (day,k),r in daily.items():
            if day!=d:
                continue
            cash=D('100000')
            capital={s:cash for s in ('touch','depth')}
            end=0
            ts=a[k]['trades']
            assert len(ts)==int(r['trades'])
            for n,t in enumerate(ts,1):
                z=ledger[d,k,n]
                assert t['key']==z['contract'] and (t.get('src') or k)==z['source']
                assert t['t_in']>=end and t['t_out']>=t['t_in']
                assert (t.get('trigger_t') or t['t_in'])<=t['t_in']
                end=t['t_out']
                if t.get('src'):
                    source=a[t['src']]['trades']
                    mates=[j for j in source if j["key"]==t["key"] and j["t_in"]==t["t_in"]]
                    if not mates and (a[t['src']].get('pos') or {}).get("t_in")==t["t_in"]:
                        mates=[a[t['src']]['pos']]
                    assert len(mates)==1 and mates[0]['entry']==t['entry'],(d,k,n)
                    if k.startswith("audit_"):
                        assert mates[0].get('exit')==t['exit'] and mates[0].get('t_out')==t['t_out'],(d,k,n)
                match(t['pnl_rs'],z['gross'])
                cash+=D(str(t['qty']))*(D(str(t['exit']))-D(str(t['entry'])))
                match(cash,z['capital'])
                count['gross checks']+=1
                for mode in capital:
                    if not z.get(mode+'_pnl'):
                        assert not r[mode]
                        capital[mode]=None
                        continue
                    balance=capital[mode]
                    assert balance is not None
                    q=int(z[mode+'_qty'])
                    assert q%65==0 and q>0
                    if mode=='depth':
                        buys=events[k,t['t_in'],'buy']['levels']
                        sells=events[k,t['t_in'],'sell']['levels']
                    else:
                        buys=[(t['entry_ask'],q+65)]
                        sells=[(t['exit_bid'],q)]
                    x,y=available(q,buys),available(q,sells)
                    buy_cost=x+service(q,x)+x*D('0.00003')
                    assert buy_cost<=balance+D('0.0000001')
                    more=available(q+65,buys+[(buys[-1][0],65)])
                    assert more+service(q+65,more)+more*D("0.00003")>balance-D('0.0000001')
                    pnl=y-service(q,y)-y*D('0.0015')-buy_cost
                    match(pnl,z[mode+'_pnl'])
                    match(y-x-pnl,z[mode+'_charges'])
                    capital[mode]+=pnl
                    match(capital[mode],z[mode+'_capital'])
                    count[mode+' fee and sizing checks']+=1
            match(cash-D(100000),r['gross'])
            for mode,c in capital.items():
                if c is not None:
                    match(c-D(100000),r[mode])
            count['accounts']+=1
        del a
    assert count['gross checks']==len(orders)
    count['sessions']=len(runs)
    files={p.name:digest(p) for p in sorted(OUT.glob("*.csv"))}
    files["comparison.html"]=digest(OUT/"comparison.html")
    for f in sorted(HERE.glob("*.py")):
        files['../'+f.name]=digest(f)
    out=dict(verified=count,frozen_hash=digest(BASE/'frozen.json'),files=files)
    (OUT/'verification.json').write_text(json.dumps(out,indent=2),'utf8')
    print(dict(count))
if __name__=='__main__':
    main()
