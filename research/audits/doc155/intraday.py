"""Read-only incident reconstruction. Not a full-engine replay. No usage of future exits for activation."""
import csv, datetime as dt, gzip, hashlib, json, os, sys
from pathlib import Path
from collections import Counter
import orjson, psutil

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent/'doc151'))
import live
from run import IST, score, bookcheck
DAY = '2026-12-21'
DATA = ROOT/'data'
PAPER = DATA/'paper'
OUT = HERE/'first_three'


def clock(t):
    return dt.datetime.fromtimestamp(t, IST).strftime('%H:%M:%S.%f')[:-3]


def write(n,x):
    (OUT/n).write_text(json.dumps(x, indent=2, ensure_ascii=False)+'\n',encoding='utf8')


def quotes(trades):
    # Use the original recorder stream and exact part names only. Stop at the
    # last completed exit plus 5 seconds. Never assume end-of-file means close.
    path=DATA/'ticks'/(DAY+'.jsonl.gz')
    first=min(t['t_in'] for t in trades)
    end=max(t['t_out'] for t in trades)+5
    keys={t['key'] for t in trades}
    rows={k:[] for k in keys}
    checks={e['depth_ns']:e for t in trades for e in (t['live_buy'],t['live_sell']) if e.get('depth_ns')}
    seen=set()
    depth={}
    registry={}
    digest=hashlib.sha256()
    with gzip.open(path,'rb') as src:
        for line in src:
            digest.update(line)
            msg=orjson.loads(line)
            ns=msg['t']
            s=ns*1e-9
            if s>end: break
            if msg['k']=='reg':
                registry={v['token'].split('!')[-1]:v['key'] for v in msg['d']
                          if v['key'] in keys and v.get('token')}
            if msg['k']!='p' or s<first-15: continue
            x=msg['d']
            if not x or not isinstance(x[0],str): continue
            key=registry.get(x[0][4:])
            if not key: continue
            if x[0].startswith('4.2!') and len(x)>=3 and isinstance(x[2],list):
                if ns in checks:
                    e=checks[ns]
                    if e['key']==key and bookcheck.book(e,x)==e.get('levels'): seen.add(ns)
                depth[key]=(s,bookcheck.book({'kind':'sell'},x))
            elif x[0].startswith('4.1!') and len(x)==23:
                bid,ask,ltp,n,ltt=[bookcheck.clean(x[j]) for j in (6,8,2,7,21)]
                if 0<bid<=ask and 0<=s-ltt<=5:
                    rows[key].append((s,bid,ask,ltp,n,depth.get(key),ltt))
    assert s>end, 'missing complete quote window'
    for key in rows: rows[key].sort(key=lambda z:z[0])
    return rows,seen,digest.hexdigest()


def executable(row,qty):
    s,bid,ask,ltp,n,depth,ltt=row
    if n>=qty: return bid
    if depth:
        when,levels=depth
        if 0<=s-when<=5 and levels and abs(levels[0][0]-bid)<.011 and all(
                a[0]>=b[0] for a,b in zip(levels,levels[1:])):
            amount=score.book_value(levels,qty)
            if amount: return amount/qty


def quote_lock(t,prices,qty):
    """Same 18% arm and 10% trailing drawdown on a realizable quote basis."""
    if t['src']!='spot_orb45':
        return None
    buy=t['entry_ask']
    result={'arm_price':1.18*buy,'paper_arm_price':1.18*t['entry']}
    arm=signal=None
    best=0.
    for z in prices:
        s=z[0]
        if signal and s-signal>5:
            result.update(expired=True)
            break
        last=executable(z,qty)
        if last is None: continue
        if signal:
            if s-signal>=1 and z[-1]>=signal:
                result.update(exit=clock(s),sell=last,net=round(qty*(last-buy)-score.fees(qty,buy*qty,True)-score.fees(qty,last*qty,False),2))
                break
            continue
        best=max(best,last)
        if not arm and last>=buy*1.18:
            arm=s
            result.update(armed=clock(s),armed_bid=last)
        if arm and last<=round(.90*best,2):
            signal=s
            result.update(signal=clock(s),threshold=round(.90*best,2),signal_bid=last)
    return result


def sampling(t,prices,qty):
    # Ten alignments of a regular 100 ms decision grid. Use only observations
    # with a packet in the interval. A packet on a boundary is visible there.
    import math
    out=[]
    for shift in range(0,100,10):
        buckets={}
        for z in prices:
            tm=math.ceil((z[0] - shift/1000)*10)*.1 + shift/1000
            if tm<=t['t_out'] and tm-z[-1]<=5:
                buckets[tm]=(tm,*z[1:])
        out.append(dict(offset_ms=shift,**quote_lock(t,list(buckets.values()),qty)))
    return out


def trace(t,rows,qty):
    buy=t['entry_ask']
    prices=[z for z in rows if t['t_in']<z[0]<=t['t_out']]
    assert prices
    # Predeclared diagnostic prototype. Only future packets after the decision
    # may fill. Drop an unfilled decision after 5s. No intraday clock restrictions.
    high=0.
    info={}
    signal=None
    for z in prices:
        s=z[0]
        last=executable(z,qty)
        if last is None: continue
        ret=100*(last/buy-1)
        high=max(high,ret)
        if signal:
            if s-signal[0]>5:
                info['expired']=True
                break
            if s-signal[0]>=1 and z[-1]>=signal[0]:
                info.update(test_exit=clock(s),test_sell=last,
                           test_net=round(qty*(last-buy)-score.fees(qty,buy*qty,True)-score.fees(qty,last*qty,False),2))
                break
            continue
        if high>=10 and ret<=.5*high:
            signal=s,'half after +10%'
        elif s-t['t_in']>=60 and high<1 and ret<=-5:
            signal=s,'no +1% and down 5% after 60s'
        if signal:
            info.update(test_signal=clock(s),test_reason=signal[1],high_at_signal=high,return_at_signal=ret)
    points={}
    for sec in (15,30,60,90,120,180,300,600,900):
        q=next((z for z in prices if sec<=z[0]-t['t_in']<=sec+3),None)
        if q: points[sec]=[clock(q[0]),q[1],executable(q,qty)]
    mx=max(prices,key=lambda z:z[1])
    lt=max(prices,key=lambda z:z[3])
    return dict(source=t['src'],count=len(prices),entry=t['time_in'],exit=t['time_out'],
                sample_ask=buy,units=qty,peak_bid=mx[1],at=clock(mx[0]),peak_ltp=lt[3],ltp_time=clock(lt[0]),
                above18_prints=sum(z[3]>=1.18*t['entry'] for z in prices),
                full_bid_high=max((executable(z,qty) or 0) for z in prices),
                marks=points,quote_lock=quote_lock(t,prices,qty),
                clock_checks=sampling(t,prices,qty) if t['src']=='spot_orb45' else None,**info)


def main():
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    OUT.mkdir(exist_ok=True)
    book=orjson.loads((PAPER/(DAY+'.json')).read_bytes())
    subset={}
    for k in live.LABELS:
        b=book[k]
        ts=b['trades'][:3]
        assert len(ts)==3
        subset[k]=dict(trades=ts,capital=ts[-1]['capital_after'])
    alternative=next(t for t in book['conductor_m']['trades'] if t['time_in']=='09:59:00')
    del book
    cutoff=max(x['trades'][-1]['t_out'] for x in subset.values())
    logs={k:[x for x in map(orjson.loads,(PAPER/f'{k}_{DAY}.jsonl').read_bytes().splitlines()) if x['t']<=cutoff] for k in subset}
    summary,table=live.price(subset,logs)
    assert all(r['status']=='priced' for r in summary)
    score.OUT=OUT
    score.save('accounts',summary)
    score.save('trades',table)
    trades=subset['conductor']['trades']
    for z in subset.values():
        for u,t in zip(z['trades'],trades):
            for f in ('t_in','t_out','src','entry','exit','key','pnl_rs','entry_ask','exit_bid'):
                assert u[f]==t[f]
    write('decisions.json',dict(through=clock(cutoff),trades=[{k:t.get(k) for k in (
        'src','entry_model','time_in','time_out','entry','exit','why','reason','peak_pts','peak_bid',
        'fill_delay_s','exit_trigger_px','exit_fill_delay_s','rules','exit_plan','live_buy','live_sell')} for t in trades],
        events=[x for x in logs['conductor'] if x['event'] in ('management','opposing_turn','pressure_expired','entry_declined')]))
    print(summary[0],flush=True)
    feed,seen,digest=quotes(trades)
    z,why=score.simulate(alternative,table[0]['capital'],'touch',(None,None))
    assert z and not why
    audit={}
    for side,stamp in [('buy',alternative['t_in']),('sell',alternative['t_out'])]:
        last=max((r for r in feed[alternative['key']] if r[0]<=stamp),key=lambda r:r[0])
        audit[side]=dict(snapshot=clock(stamp),quote=clock(last[0]),bid=last[1],ask=last[2],
                         journal=z['entry' if side=='buy' else 'exit'],
                         matches=abs(last[2 if side=='buy' else 1]-z['entry' if side=='buy' else 'exit'])<.001)
    write('alternative.json',dict(quote_audit=audit,repriced=z))
    results=[]
    balances={k:score.CASH for k in ('touch','stress','depth')}
    for t,row in zip(trades,table[:3]):
        events=[dict(t[k],aligned=t[k]['depth_ns'] in seen) for k in ('live_buy','live_sell')]
        checks={}
        for mode,cash in list(balances.items()):
            value,err=score.simulate(t,cash,mode,events)
            checks[mode]=value or err
            if value: balances[mode]=value['capital']
            else: del balances[mode]
        assert round(checks['touch']['pnl'],2)==row['net']
        results.append(dict(**trace(t,feed[t['key']],row['units']),pricing=checks))
    write('quotes.json',dict(prefix_sha256=digest,matching_depth_packets=len(seen),paths=results,balances=balances))
    print('Verified quote paths',len(results),'depth',len(seen),'end',balances)


if __name__=='__main__':
    main()
