"""Account for earlier exits conditional on frozen main entries. Separate from full-engine results."""
from score import data,save,simulate,MAIN,NAMES
from analysis149 import stats_for
import datetime as dt

def time_ist(t):
    return dt.datetime.fromtimestamp(t,dt.timezone(dt.timedelta(hours=5,minutes=30))).isoformat(timespec='milliseconds')[11:23]

def evaluate(done,trades,common,idx,add,table,rs):
    ds=common['touch']
    if not ds:
        return
    add('## Expiry exposure')
    add('Expiry status uses the first current NIFTY option expiry in the tape registry. No price move or trading outcome is used for this classification.')
    expiry=[]
    for status,title in [(True,'Expiry'),(False,'Other')]:
        for k in MAIN:
            subset=[idx[d,k] for d in ds if idx[d,k]['near_expiry'] and (d==idx[d,k]['near_expiry'])==status]
            if subset:
                r=stats_for(subset,'touch')
                expiry.append(dict(segment=title,account=k,**r))
    save('expiry',expiry)
    table(['Type','Account','Days','N','Up/down/flat','Net','Median day','Without best day'],
        [[x['segment'],NAMES[x['account']],x['days'],x['trades'],f"{x['green']}/{x['red']}/{x['flat']}",rs(x['pnl']),rs(x['median']),rs(x['ex_best'])] for x in expiry])
    add('## Can the same entries do better with a different exit?')
    active=[d for d in ds if (done[d]/'bookcheck.json').exists()]
    if not active:
        add("Raw packet check pending.")
        return
    add(f"Separate calculation on {len(active)} of the {len(ds)} commonly priced sessions. The entry schedule stays fixed. Every trade is repriced at ask/bid with fees and subsequent all-in quantities recalculated. Freed time earns nothing. This isolates the exit effect and cannot test any new entries or changes in later entry eligibility.")
    add("**Filler bracket** applies Apex Edge’s −10%, +20% or 30 minutes only to Summit’s spot_pb45 trades. Use the first observed bid crossing the line relative to the entry ask or the first valid quote after 30 minutes. **Opposite reversal** signals when the independently running confirmed reversal book actually buys the other direction while this position is open. Each alternative sells at the first valid new bid 1–5 seconds after its signal, strictly before the original exit. If unavailable, keep the original exit. This assumes full quantity at the bid. The event ledger shows displayed size.")
    checks,records=[],[]
    paths={(t['day'],t['account'],t['n']):t for t in trades}
    tests=[('bracket',MAIN[0])]+[('opposite',k) for k in MAIN]
    for d in active:
        cache=data(done[d]/'bookcheck.json')
        orders={(x['account'],x['n']):x for x in cache['orders']}
        for test,k in tests:
            r=idx[d,k]
            cash=100000.
            changed=saved=cut=filled=0
            for i in range(1,r['trades']+1):
                t=paths[d,k,i]
                o=orders[k,i]
                e=o[test+'_fill']
                if e:
                    assert o['t0']<o[test]<e['t']<o['t1']
                    changed+=1
                    saved+=int(e['bid']>t['bid'])
                    cut+=int(e['bid']<t['bid'])
                bid=e['bid'] if e else t['bid']
                row=dict(entry_ask=t['ask'],entry_bid=t['ask'],exit_bid=bid,exit_ask=bid,trade_age_in=0,exit_quote_age=0)
                v,issue=simulate(row,cash,'touch',[None,None])
                assert not issue
                if o[test] is not None:
                    if e and e['qty']>=v['qty']:
                        filled+=1
                    records.append(dict(day=d,account=k,test=test,n=i,source=t['source'],contract=t['contract'],entry=t['entry_time'],
                        signal=time_ist(o[test]),trigger=o['reason'] if test=='bracket' else 'opposite confirmation',
                        exit=time_ist(e['t']) if e else None,old_exit=t['exit_time'],old_bid=t['bid'],
                        new_bid=bid,qty=v['qty'],displayed=e['qty'] if e else None,
                        available=bool(e) and e['qty']>=v['qty'],old_net=t['touch_pnl'],new_net=round(v['pnl'],4)))
                cash=v['capital']
            delta=(cash-100000)-r['touch']
            if not changed:
                assert abs(delta)<.001
                delta=0.
            checks.append(dict(day=d,account=k,test=test,changed=changed,higher_bid=saved,lower_bid=cut,top_covered=filled,
                before=r['touch'],after=round(cash-100000.,4),change=round(delta,4)))
    save("earlier_exits",records)
    save("earlier_days",checks)
    rows=[]
    for mode,k in tests:
        a=[r for r in checks if r['account']==k and r['test']==mode]
        s=lambda key:sum(x[key] for x in a)
        rows.append([NAMES[k],mode,s('changed'),f"{s('higher_bid')}/{s('lower_bid')}",s('top_covered'),rs(s('change')),
                     rs(s('change')-max(x['change'] for x in a)),sum(x['before']<0 for x in a),sum(x['after']<0 for x in a)])
    table(['Account','Exit test','Earlier','Higher/lower bid','Size covered','Net Δ','Δ ex-best day','Red before','Red after'],rows)
    add("[Earlier exit events](../research/audits/doc149/results/earlier_exits.csv) · [Day-level exit effects](../research/audits/doc149/results/earlier_days.csv) · The higher/lower counts compare bids directly. The net change includes changes to later quantities. Subtracting the largest daily improvement tests dependence on one favorable event.")
