"""Align actual engine entries and attribute P&L differences. No resimulation."""
from collections import defaultdict
from itertools import permutations
from score import MAIN, ALL, save

C,F=MAIN
FEATURES=("clock","plan","pressure")

def account(features):
    return "trial_"+"_".join(f for f in FEATURES if f in features) if features else C

def analyze(days,idx,ledger):
    records=defaultdict(dict)
    for t in ledger:
        if t['day'] in days:
            group=records[t['day'],t['account']]
            key=t['tin'],t['contract']
            assert key not in group
            group[key]=t
    pairs=[]
    amounts=[]
    contributions=[]
    for day in days:
        def value(k):
            return idx[day,k]['touch']
        ref=records[day,C]
        for k in ALL[1:]:
            trial=records[day,k]
            parts=defaultdict(float)
            for key in sorted(ref.keys()|trial.keys()):
                a,b=ref.get(key),trial.get(key)
                if a is None:
                    tag='added'
                elif b is None:
                    tag='absent'
                elif (a['tout'],a['touch_exit'])!=(b['tout'],b['touch_exit']):
                    tag='different exit'
                elif a['touch_qty']!=b['touch_qty']:
                    tag='different lots'
                else:
                    tag='same fills'
                change=(b or {}).get('touch_pnl',0)-(a or {}).get('touch_pnl',0)
                if tag=='same fills':
                    assert abs(change)<1e-6
                parts[tag]+=change
                row=dict(day=day,trial=k,entry_time=(a or b)['entry_time'],contract=key[1],
                         category=tag,change=round(change,6))
                for item,label in ((a,'summit_'),(b,'trial_')):
                    if item:
                        for col in ('n','source','plan','exit_time','touch_qty','touch_pnl','reason','ret_pct'):
                            row[label+col]=item[col]
                pairs.append(row)
            assert abs(sum(parts.values())-value(k)+value(C))<.001
            amounts.append(dict(day=day,account=k,added=round(parts['added'],4),
                                absent=round(parts['absent'],4),exit_changed=round(parts['different exit'],4),
                                size_carry=round(parts['different lots'],4),net_change=round(value(k)-value(C),4)))
        # Split interaction effects by averaging the marginal gain over all six orders of adding features.
        means=defaultdict(float)
        for perm in permutations(FEATURES):
            for i,f in enumerate(perm):
                means[f]+=(value(account(perm[:i+1]))-value(account(perm[:i])))/6
        assert abs(sum(means.values())-value(F)+value(C))<.001
        contributions.append(dict(day=day,**{k:round(means[k],6) for k in FEATURES},
                                  net_change=round(value(F)-value(C),4)))
    save('entry_pairs',pairs)
    save('impact',amounts)
    save('contributions',contributions)
    features=[]
    for f in FEATURES:
        deltas=[row[f] for row in contributions]
        without=account(set(FEATURES)-{f})
        alone=account([f])
        features.append(dict(feature=f,
              alone=sum(idx[d,alone]['touch']-idx[d,C]['touch'] for d in days),
              last=sum(idx[d,F]['touch']-idx[d,without]['touch'] for d in days),
              average=sum(deltas),up=sum(x>0 for x in deltas),down=sum(x<0 for x in deltas)))
    results=[]
    for k in ALL:
        trades=[t for d in days for t in records[d,k].values()]
        runners=[(d,key) for d in days for key,z in records[d,C].items() if z['exit']>=1.2*z['entry']-1e-8]
        losses=[t for t in trades if t['touch_pnl']<0]
        keeps=[records[d,k][key] for d,key in runners if key in records[d,k]]
        def big(ts):
            return sum(t["exit"]>=1.2*t["entry"]-1e-8 for t in ts)
        results.append(dict(account=k,runners=big(trades),baseline_runners=len(runners),matched=len(keeps),
                   retained=big(keeps),losers=len(losses),deep=sum(t['exit']<=.9*t['entry']+1e-8 for t in losses),
                   stalled_losses=sum(t['peak_pct']<3 for t in losses),
                   long_losses=sum(t['hold_s']>=900 for t in losses),
                   won=round(sum(t['touch_pnl'] for t in trades if t['touch_pnl']>0),2),
                   lost=round(sum(t['touch_pnl'] for t in losses),2),
                   giveback=round(sum(idx[d,k]['touch_from_peak'] for d in days if idx[d,k]['touch_booked_peak']>0),2)))
    save('outcomes',results)
    return features,results
