"""Stand-alone arithmetic checks. Python 3.10+. Run without -O, no Apex imports."""
import csv
import json
import hashlib
import math
from statistics import mean
from collections import defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parent
E=ROOT/'evidence'

def rows(s):
    with (E/s).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def data(s):
    return json.loads((E/s).read_text(encoding='utf-8'))
def same(a,b,eps=.01001):
    assert abs(float(a)-float(b))<=eps,(a,b)

def verify():
    assert __debug__, 'Run with assertions enabled'
    if (ROOT/'MANIFEST.sha256').exists():
        for row in (ROOT/'MANIFEST.sha256').read_text(encoding='utf-8').splitlines():
            digest,name=row.split('  ',1)
            p=(ROOT/name).resolve()
            assert ROOT in p.parents and hashlib.sha256(p.read_bytes()).hexdigest()==digest,name
    audit=data('checks.json')
    for n in ['149','150']:
        days=rows('daily_'+n+'.csv')
        assert len(set(r['day'] for r in days))==len(days)==41
        for s in rows('comparisons.csv'):
            if s['study']!=n:continue
            basis=s['basis']
            matched=[r for r in days if all(v for k,v in r.items() if k.endswith('_'+basis) and not k.endswith(('_wins','_losses')))]
            k=s['account']+'_'
            same(len(matched),s['days'])
            same(sum(float(r[k+basis]) for r in matched),s['total'])
            same(sum(int(r[k+'trades']) for r in matched),s['trades'])
            if basis=='touch':
                for metric in ('wins','losses'):
                    same(sum(int(r[k+'touch_'+metric]) for r in matched),s[metric])
    print('Both 41-date studies and common-date cost sensitivities reconcile.')
    tr=rows('selected_trades_150.csv')
    for key in ('conductor','trial_plan_pressure'):
        a=[r for r in tr if r['account']==key]
        assert len(a)==237
        n=sum(float(x['touch_pnl'])<0 and float(x['peak_pct'])<3 for x in a)
        big=sum(float(x['exit'])>=1.2*float(x['entry'])-1e-8 for x in a)
        assert (n,big)==((43,32) if key=='conductor' else (44,33))
    p=[x for x in tr if x['pressure_delay'] and x['account']=='trial_plan_pressure']
    assert len(p)==3 and sum(float(r['sell_top'])<float(r['qty']) for r in p)==2
    print('Runner, stalled loss and pressure sale counts reconcile.')
    for d in audit['performance']:
        a=rows('minute_%sdec.csv'%d['day'])
        assert len(a)==374
        for k,col in (('over300','over300'),('over1000','over1000'),('n','steps')):
            same(sum(int(r[k]) for r in a),d[col])
        same(max(float(r['max']) for r in a),d['peak'])
        same(sum(float(r['sum_ms']) for r in a)/d['steps'],d['mean_ms'])
    m=rows('probability_marks.csv')
    for label in ('all','paired','minute'):
        eligible=[r for r in m if label=='all' or r['old'] and (label!='minute' or int(r['sec'])==60)]
        tgt=audit['brier'][label]
        assert len(eligible)==tgt['marks']
        for col in (['p','flat','reference'] if label=='all' else ['old','p']):
            loss=defaultdict(list)
            for r in eligible:loss[r['id']].append((float(r[col])-float(r['y']))**2)
            assert len(loss)==tgt['trades']
            same(mean(map(mean,loss.values())),tgt[col],.0000051)
    print('Minute-log aggregates and trade-weighted Brier scores reconcile.')
    paper=rows('paper_21dec.csv')
    active=[x for x in paper if x['account']=='conductor']
    assert len(paper)==12 and len(active)==3
    assert len({tuple(v for k,v in r.items() if k not in ('account','plan')) for r in paper})==3
    depth=data('fill_depth.json')
    def sweep(blocks,q):
        out=0.
        for p,n in blocks:
            take=min(n,q)
            q-=take
            out+=take*p
            if q==0:return out
        raise AssertionError('Incomplete depth')
    def fees(q,amt,buy):
        return (20*math.ceil(q/3510)+.0003563*amt)*1.18+amt*(.00003 if buy else .0015)
    for mode in ('touch','depth','stress'):
        cash=100000.
        for trade,book in zip(active,depth):
            assert trade['start']==book['time']
            q=int(trade[mode+'_qty'])
            assert q>0 and q%65==0
            ask=float(trade['ask'])*(1.0025 if mode=='stress' else 1)
            bid=float(trade['bid'])*(.9975 if mode=='stress' else 1)
            buy=sweep(book['asks'],q) if mode=='depth' else q*ask
            sell=sweep(book['bids'],q) if mode=='depth' else q*bid
            assert buy+fees(q,buy,True)<=cash and (q+65)*ask+fees(q+65,(q+65)*ask,True)>cash
            cash+=sell-buy-fees(q,buy,True)-fees(q,sell,False)
            same(cash,trade[mode+'_balance'])
        same(cash-100000,audit['journal']['net'][mode])
    print('All four saved paper records and three pricing scenarios reconcile.')
if __name__=='__main__':
    verify()
