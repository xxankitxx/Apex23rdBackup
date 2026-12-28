"""Current campaign only. Verify outcomes from snapshots, joined to the independent tape inventory.
Mark partial and unpriced paths, never mix them with completed sessions.
"""
from report import *
import time,re
def one(d,k,b,closed):
    cap=CASH;charges=0;events=[];basis=Counter();stress=0;why=Counter();running=0;peak=0
    for i,t in enumerate(b['trades']):
        assert t['true_fill'] and not t.get('adjustment')
        price=t['fill_entry'];sell=t['fill_exit'];q=t['qty']
        assert q==t['lots']*65 and q>0 and t['t_in']<=t['t_out'] and price>0 and sell>=0
        bf=round(fees(q,price*q,True,d),2);sf=fees(q,sell*q,False,d)
        expected=round(q*(sell-price)-bf-sf,2)
        assert abs(t['net_rs']-expected)<.011 and abs(t['buy_fee']-bf)<.011 and abs(t['fees_rs']-round(bf+sf,2))<.011,(d,k,'net')
        assert q*price+bf<=cap+.01,(d,k,'cash')
        assert not i or b['trades'][i-1]['t_out']<=t['t_in'],(d,k,'overlap')
        cap=round(cap+t['net_rs'],2);charges+=t['fees_rs']
        assert abs(cap-t['capital_after'])<=.011,(d,k,'balance')
        basis.update([t['fill_in'],t['fill_out']])
        why.update(x for x in (t.get('fill_in_why'),t.get('fill_out_why'))if x)
        stress+=.0025*q*(price+sell)
        running+=t['net_rs'];peak=max(peak,running)
        events.append(dict(day=d,account=k,id=i,book=t.get('src','unassigned'),key=t['key'],entry=t['t_in'],tOut=t['t_out'],
                      trigger=t.get('trigger_t'),side=t['rr'],start=t['time_in'],end=t['time_out'],hold=round(t['t_out']-t['t_in'],2),
                      expiry=d==t['expiry'],regime=reg(t),align=aligned(t),fillRegime=t.get('regime'),rr=t.get('rr'),
                      entryAsk=t.get('entry_ask'),exitBid=t.get('exit_bid'),buy=price,sell=sell,qty=q,
                      fees=t['fees_rs'],net=t['net_rs'],returnPct=round(100*t['net_rs']/(q*price),4),reason=t.get('reason'),
                      inBasis=t['fill_in'],outBasis=t['fill_out'],basis=t['fill_in']+'/'+t['fill_out'],
                      inWhy=t.get('fill_in_why'),outWhy=t.get('fill_out_why'),unpriced=bool(t.get('unpriced')),after=cap))
    assert abs(cap-b['capital'])<.011,(d,k,'independent cash reconciliation')
    n=len(events);pnl=round(cap-CASH,2)
    return dict(day=d,account=k,complete=closed,valid=closed and not b['pos'] and not basis['ltp'] and not any(t['unpriced'] for t in events),open=bool(b['pos']),
          trades=n,wins=sum(t['net']>0 for t in events),losses=sum(t['net']<0 for t in events),profit=pnl,fees=round(charges,2),
          swept=sum(t['basis']=='sweep/sweep' for t in events),sweepLegs=basis['sweep'],touchLegs=basis['touch'],ltpLegs=basis['ltp'],
          stressAtFixedSize=round(pnl-stress,2),peakBooked=round(peak,2),gaveBackBooked=round(peak-pnl,2),events=events)
def load_status():
    queue=read(B/('recovery.json' if (B/'recovery.json').is_file() else 'status.json'))
    return {**{d:B/'sessions'/r for d,r in queue['done'].items()},**{d:B/'sessions'/r for _,d,r in queue['running'].values()},
        **{d:B/'sessions'/r for d,r in queue['failed'].items() if (B/'sessions'/r/'finished.json').exists()}}
def verify_market(d,r):
    checks=read(F/(d+'.json'))if (F/(d+'.json')).exists() else None
    ended=read(r/'finished.json') if (r/'finished.json').exists() else None
    i=read(r/'input.json');v=read(r/'started.json')
    result=dict(day=d,run=r.name,manifestAvailable=checks is not None,finished=ended is not None,
       accounts=len(v['accounts']),bookCount=len(v['books']),timing=0,verified=False)
    assert set(v['accounts'])==set(A) and v['day']==d
    result['workerSHA']=hashlib.sha256((r/'worker.py').read_bytes()).hexdigest()
    if checks:
        q=quality(d)
        result.update(q);assert {x['part']:x['sha256']for x in checks['parts']}==i['parts']
    engine=(r/'logs/engine.log').read_text('utf8',errors='replace')
    result['engineExceptions']=sum(1 for l in engine.splitlines() if re.search(r'Traceback|Error:|Exception:',l))
    result['memBreak']='loaded' if 'carry a fall top' in engine else 'unavailable' if 'mem_brk: no trade possible' in engine else 'unknown'
    if ended:
        raw=(r/'logs/replay.log').read_text('utf8',errors='replace')
        match=re.findall(r'fast replay: (\d+) engine steps in .*?\((?:.*?), (\d+) packets\)',raw)
        result.update(steps=ended['steps'],processed=ended['packets'],elapsedMin=round(ended['seconds']/60,2),marketAsOf='END')
        if match:
            n,count=map(int,match[-1]);result['stepCheck']=n+1==ended['steps'];result['applied']=count
        if checks:
            result['perPart']=all(ended['counts'].get(str(i),[0])[0]==p['packets']for i,p in enumerate(checks['parts'],1))
            result['verified']=bool(result.get('stepCheck') and result['perPart'] and result.get('applied')==result['packets']==ended['packets'] and not result['engineExceptions'])
            assert read(r/'engine.json')['day']==d
    else:
        pulse=read(r/'pulse.json');result.update(marketAsOf=pulse['market'],steps=pulse['steps'],processed=pulse['packets'],elapsedMin=round(pulse['seconds']/60,2))
    return result
def main():
    snap=[];results={};issues=[];alltr=[];source={}
    for d,r in sorted(load_status().items()):
        dest=r/'paper'/(d+'.json')
        if not (dest.is_file() and (r/'started.json').is_file() and (r/'pulse.json').is_file()):continue
        market=verify_market(d,r);snap.append(market)
        try:db=orjson.loads(dest.read_bytes())
        except orjson.JSONDecodeError:db=json.loads(dest.read_bytes())
        for k in A:
            out=one(d,k,db[k],market['verified']);out['marketAsOf']=market['marketAsOf']
            out['finished']=market['finished']
            results[d,k]=out
            for t in out['events']:alltr.append(dict(t,finished=market['finished'],verified=market['verified']))
        if market['verified']:
            source[d]=dict()
            for k,b in db.items():
                records=b['trades']
                if not records or k in A:continue
                for x in records:
                    if x.get('adjustment'):continue
                    t=dict(day=d,source='current',book=k,entry=x['t_in'],exit=x['t_out'],state=reg(x),side=x['rr'],
                       expiry=d==x.get('expiry'),align=aligned(x),key=x['key'],basis='touch/touch',missing=None,stressPct=None)
                    a=x.get('entry_ask');z=x.get('exit_bid')
                    if not a or not z or a<=0 or z<=0 or not x.get('qty'):t['missing']='no price'
                    else:
                        q=x['qty']
                        t['returnPct']=round(100*net(q,a,z,d)/(q*a),5);t['stressPct']=round(100*net(q,a*1.0025,z*.9975,d)/(q*a),5)
                    source[d].setdefault(k,[]).append(t)
        del db
    table('current_inputs',snap);table('current_daily',({k:v for k,v in x.items() if k!='events'}for x in results.values()))
    table('current_fills',alltr)
    groups=defaultdict(list)
    for d in source:
        for k,orders in source[d].items():
            for t in orders:
                for f,part in [('all','all'),('regime',t['state']),('agreement',str(t['align'])),('expiry',str(t['expiry']))]:
                    groups['current',k,f,part].append(t)
    table('current_source_regimes',bookrows(groups))
    c=[];attribution=[]
    for base in ['conductor','trial_summit']:
        for k in A:
            for sample,days in [('all',[x['day']for x in snap if x['verified'] and not x['knownDefect']]),('unbroken',[x['day']for x in snap if x['verified'] and x['whole']])]:
                a=compare(results,base,k,days,'full_engine')
                if not a:continue
                total=Counter()
                for d in days:
                    x,y=results[d,base],results[d,k]
                    if not x['valid']or not y['valid']:continue
                    delta=differences(x,y)
                    assert abs(y['profit']-x['profit']-delta['avoidedNet']-delta['newNet']-delta['sharedNet'])<.02
                    total.update(delta)
                    if sample=='all':attribution.append(dict(day=d,base=base,policy=k,**delta))
                c.append(dict(a,sample=sample,**{n:round(v,2) for n,v in total.items()}))
    table('current_comparison',c);table('current_attribution',attribution)
    print(len(snap),'days in progress or complete,',sum(x['verified'] for x in snap),'verified,',len(alltr),'closed account entries checked including incomplete dates')
if __name__=='__main__':
    psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    main()
