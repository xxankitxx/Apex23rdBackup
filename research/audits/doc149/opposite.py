"""Exploratory loss-only exit. No additional trading after an exit. Never used in full-engine results."""
import collections, csv, gzip, hashlib, math, sys, time, zlib, os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import orjson
from score import data, OUT, BASE, MAIN, run_paths, ROOT, save, simulate, book_value
from worker import write
from bookcheck import clean

def inspect(pair):
    d,p=pair
    evidence=data(p/'bookcheck.json')
    signals=[z for z in evidence['orders'] if z['opposite'] and z['opposite_fill']]
    if not signals or d=='2026-10-19':
        return []
    cache=p/'underwater.json'
    digest=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    if cache.exists() and data(cache)['version']==digest:
        return data(cache)['observations']
    raw=orjson.loads((p/'paper'/(d+'.json')).read_bytes())
    for o in signals:
        t=raw[o['account']]['trades'][o['n']-1]
        o.update(day=d,key=t['key'],entry_ask=t['entry_ask'])
        assert t['t_in']==o['t0'] and t['t_out']==o['t1']
    del raw
    todo=sorted([(round(x['opposite']*10)*100000000,i,'signal') for i,x in enumerate(signals)]
              +[(round(x['opposite_fill']['t']*1e9),i,'arrival') for i,x in enumerate(signals)], reverse=True)
    targets={s['key'] for s in signals}
    last,books,layout,toks={},{},{},{}
    def snap(ns,i,kind):
        o=signals[i]
        t,px,ask,qty=last.get(o['key'],(0,0,0,0))
        bt,levels=books.get(o['key'],(0,[]))
        o.update({kind+'_bid':px,kind+'_ask':ask,kind+'_qty':qty,kind+'_age':(ns-t)*1e-9,
                  kind+'_book_age':(ns-bt)*1e-9 if bt else None,kind+'_bids':levels})
        if kind=='arrival':
            assert abs(ns-t)<1024 and px==o['opposite_fill']['bid'],(d,ns,t,px)
    for no,part in enumerate(evidence['provenance']['tapes']):
        if not todo:
            break
        first=True
        try:
            with gzip.open(ROOT/'data/ticks'/part,'rb') as fp:
                for line in fp:
                    try:
                        rec=orjson.loads(line)
                    except ValueError:
                        continue
                    if rec.get('k')=='meta':
                        continue
                    ns=int(rec.get('t',0))
                    # All packets at the signal boundary may be used. For the alternative exit
                    # record exactly the first fresh bid already chosen by bookcheck, within ns rounding tolerance.
                    while todo and ns>todo[-1][0]+(512 if todo[-1][2]=='arrival' else 0):
                        snap(*todo.pop())
                    if not todo:
                        break
                    x=rec.get('d')
                    if rec.get('k')=='reg':
                        new={z.get("id"):z["key"] for z in x}
                        if (no and first) or any(i in layout and layout[i]!=v for i,v in new.items()):
                            last.clear()
                            books.clear()
                        first=False
                        layout=new
                        toks={z["token"].split("!")[-1]:z["key"] for z in x if z["key"] in targets and z.get("token")}
                        continue
                    if rec.get('k')!='p' or not x or not isinstance(x[0],str):
                        continue
                    k=toks.get(x[0][4:])
                    if k is None:
                        continue
                    if x[0].startswith('4.1!') and len(x)==23:
                        last[k]=(ns,clean(x[6]),clean(x[8]),clean(x[7]))
                    if x[0].startswith('4.2!') and len(x)>=3 and isinstance(x[2],list):
                        books[k]=(ns,[[clean(a[0]),int(clean(a[1]))] for a in x[2][:5] if isinstance(a,list)
                                    and len(a)>=8 and clean(a[0])>0 and clean(a[1])>0])
        except (EOFError,OSError,zlib.error):
            continue
    assert not todo
    for o in signals:
        o['below']=0<=o['signal_age']<=5 and 0<o['signal_bid']<=o['signal_ask'] and o['signal_bid']<o['entry_ask']
        del o['opposite_fill']
    write(cache,dict(version=digest,observations=signals))
    return signals

def calculate(signals):
    with (OUT/'trades.csv').open(encoding='utf-8-sig') as f:
        ledger=list(csv.DictReader(f))
    with (OUT/'daily.csv').open(encoding='utf-8-sig') as f:
        daily=list(csv.DictReader(f))
    source={(s['day'],s['account'],s['n']):s for s in signals}
    assert len(source)==len(signals)
    changed,results=[],[]
    for x in daily:
        k,d=x['account'],x['day']
        if k not in MAIN or x["status"]!='scored' or not x["touch"]:
            continue
        orders=[t for t in ledger if t['account']==k and t['day']==d]
        for mode in ('touch','displayed'):
            cash=100000.
            n=0
            for t in orders:
                ask=float(t['ask'])
                bid=float(t['bid'])
                row=dict(entry_ask=ask,entry_bid=ask,exit_bid=bid,exit_ask=bid,trade_age_in=0,exit_quote_age=0)
                z,issue=simulate(row,cash,"touch",[None,None])
                assert not issue
                q=z['qty']
                o=source.get((d,k,int(t['n'])))
                if o and o['below']:
                    exit_px=o['arrival_bid']
                    method="touch"
                    if mode=='displayed':
                        if o['arrival_qty']>=q:
                            method="top"
                        else:
                            levels=o['arrival_bids']
                            amount=book_value(levels,q)
                            if (amount is not None and 0<=o['arrival_book_age']<=5 and abs(levels[0][0]-exit_px)<.001
                                    and levels==sorted(levels,key=lambda v:-v[0])):
                                exit_px=amount/q
                                method="five levels"
                            else:
                                method="keep original"
                                exit_px=bid
                    n+=int(method!='keep original')
                    row.update(exit_bid=exit_px,exit_ask=exit_px)
                    z,issue=simulate(row,cash,"touch",[None,None])
                    assert not issue
                    changed.append(dict(day=d,account=k,n=t['n'],source=t['source'],scenario=mode,signal=o['opposite'],
                           entry_ask=ask,signal_bid=o['signal_bid'],exit_px=exit_px,qty=q,displayed=o['arrival_qty'],
                           method=method,original=t['touch_pnl'],new=round(z['pnl'],4),actual_exit_bid=bid))
                cash=z['capital']
            change=(cash-100000)-float(x['touch'])
            if n==0:
                assert abs(change)<.001
                change=0.
            results.append(dict(day=d,account=k,scenario=mode,changed=n,base=float(x["touch"]),
                         alternate=round(cash-100000,4),gain=round(change,4)))
    save("opposite_observations",signals)
    save("opposite_conditional",changed)
    save("opposite_daily",results)
    for k in MAIN:
        for m in ('touch','displayed'):
            a=[x for x in results if x['account']==k and x['scenario']==m]
            print(k,m,len(a),sum(x['changed'] for x in a),round(sum(x['gain'] for x in a),2),sum(x['alternate']<0 for x in a))
if __name__=='__main__':
    c,done=run_paths()
    assert len(done)==len(c['days'])
    with ProcessPoolExecutor(max_workers=4) as ex:
        signals=[s for chunk in ex.map(inspect,done.items()) for s in chunk]
    calculate(signals)
