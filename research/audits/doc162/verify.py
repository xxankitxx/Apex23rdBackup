"""Doc 162. Read saved tables only. No engine imports, sockets, tick files or simulations.
Run from ApexOptions with py -3.13 -B research/audits/doc162/verify.py
Writes its own evidence folder only. A later workspace may produce different SHA-256 values.
"""
import csv, hashlib, json, math, statistics as st
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / 'evidence'
OUT.mkdir(exist_ok=True)
sources = set()
def source(p):
    p = ROOT / p
    sources.add(p)
    return p
def read(p):
    return json.loads(source(p).read_text(encoding='utf-8-sig'))
def lines(p):
    return [json.loads(x) for x in source(p).read_text(encoding='utf-8-sig').splitlines() if x.strip()]
def table(p):
    with source(p).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def save(name, rows):
    with (OUT/name).open('w', encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def perf(d):
    values=lines('data/logs/perf_2026-12-%s.jsonl'%d)
    r=[v for v in values if '09:16'<=v['mkt']<'15:30']
    assert len(r)==len(set(x['mkt'] for x in r))==374
    save('minute_%sdec.csv'%d,[{k:v[k] for k in ('mkt','n','sum_ms','max','over300','over1000')} for v in r])
    peak=max(r,key=lambda x:x['max'])
    return dict(day=d,minutes=len(r),steps=sum(x['n'] for x in r),
        over300=sum(x['over300'] for x in r),over1000=sum(x['over1000'] for x in r),
        peak=peak['max'],peak_minute=peak['mkt'],
        mean_ms=round(sum(x['sum_ms'] for x in r)/sum(x['n'] for x in r),3),
        max_books_phase=max(x['ph'].get('step:books',[0,0])[1] for x in r),
        max_one_hz_phase=max(x['ph'].get('step:one-hz',[0,0])[1] for x in r))

def audit(n):
    prefix='research/audits/doc%d/results/'%n
    days=table(prefix+'daily.csv')
    runs=table(prefix+'runs.csv')
    assert len({v['day'] for v in runs})==len(runs)==42
    sample={v['day'] for v in runs if v['status']=='scored'}
    assert len(sample)==41 and '2026-10-19' not in sample
    names=sorted(set(r['account'] for r in days))
    ix={(r['day'],r['account']):r for r in days if r['status']=='scored'}
    assert len(ix)==len(days)-len(names)==41*len(names)
    checks=table(prefix+'summary.csv')
    out=[]
    for mode in ['touch','depth','stress']:
        common=[d for d in sorted(sample) if all(ix[d,k][mode] for k in names)]
        for key in names:
            rs=[ix[d,key] for d in common]
            pnl=[float(r[mode]) for r in rs]
            delta=[round(v-float(ix[d,'conductor'][mode]),4) for d,v in zip(common,pnl)]
            pick=dict(study=n,account=key,basis=mode,days=len(rs),trades=sum(int(r['trades']) for r in rs),
                wins=sum(int(r[mode+'_wins']) for r in rs),losses=sum(int(r[mode+'_losses']) for r in rs),
                green=sum(v>0 for v in pnl),red=sum(v<0 for v in pnl),total=round(sum(pnl),2),
                median=round(st.median(pnl),2),worst=round(min(pnl),2),best=round(max(pnl),2),
                change=round(sum(delta),2),better=sum(x>.01 for x in delta),worse=sum(x<-.01 for x in delta),
                change_without_biggest=round(sum(delta)-max(delta),2))
            if mode=='touch':
                ref=next(a for a in checks if a['mode']==mode and a['account']==key and a['cohort']==('all eight' if n==150 else 'pooled'))
                assert abs(pick['total']-float(ref['pnl']))<=.011
                assert all(pick[m]==int(ref[m]) for m in ('trades','wins','losses','green','red'))
            out.append(pick)
    csvrows=[]
    for d in sorted(sample):
        line=dict(day=d)
        for k in names:
            v=ix[d,k]
            line.update({k+'_'+f:v[f] for f in ['trades','touch_wins','touch_losses','touch','depth','stress']})
        csvrows.append(line)
    save('daily_%d.csv'%n,csvrows)
    return out,ix

def calcfee(q,v,buy):
    return (20*math.ceil(q/3510)+v*.0003563)*1.18 + v*(.00003 if buy else .0015)
def total(levels,q):
    v=0.
    for p,n in levels:
        fill=min(n,q)
        v+=fill*p
        q-=fill
        if not q:
            return v
    raise ValueError("Insufficient displayed quantity")
def journal():
    b=read('data/paper/2026-12-21.json')
    out=[]
    identical=[]
    levels=[]
    for name in ('conductor','trial_summit','trial_entry','trial_plan_pressure'):
        book=b[name]
        assert not book['pos'] and not book['owner']
        trades=book['trades']
        assert abs(book['capital']-100000-sum(t['pnl_rs'] for t in trades))<.01
        identical.append([[r[k] for k in ('key','src','t_in','t_out','qty','entry','exit','entry_ask','exit_bid','pnl_rs','reason')] for r in trades])
        cash={s:100000. for s in ('touch','stress','depth')}
        for t in trades:
            a,z=t['live_buy'],t['live_sell']
            if name=='conductor':
                levels.append(dict(contract=t['key'],time=t['time_in'],asks=a['levels'],bids=z['levels']))
            for q,k in [(a,'buy'),(z,'sell')]:
                p='ask' if k=='buy' else 'bid'
                assert (q['book'],q['key'],q['kind'])==(name,t['key'],k)
                assert abs(q['t']-t['t_in' if k=='buy' else 't_out'])<=.01
                assert 0<=q['age']<=5 and 0<=q['depth_age']<=5
                assert 0<q['bid']<=q['ask'] and abs(q['levels'][0][0]-q[p])<.011
                prices=[px for px,size in q['levels'] if size>0 and px>0]
                assert len(prices)==len(q['levels']) and prices==sorted(prices,reverse=k=='sell')
            assert (a['ask'],z['bid'])==(t['entry_ask'],t['exit_bid'])
            row=dict(account=name,source=t['src'],contract=t['key'],start=t['time_in'],end=t['time_out'],
                plan=t.get('exit_plan',''),reason=t['reason'],paper_qty=t['qty'],paper_buy=t['entry'],paper_sell=t['exit'],
                gross=t['pnl_rs'],ask=a['ask'],bid=z['bid'],ask_displayed=a['levels'][0][1],bid_displayed=z['levels'][0][1])
            for mode,balance in cash.items():
                cost=a['ask']*(1.0025 if mode=='stress' else 1.)
                sale=z['bid']*(.9975 if mode=='stress' else 1.)
                for units in range(int(balance/(65*cost))*65,0,-65):
                    buy=total(a['levels'],units) if mode=='depth' else units*cost
                    if buy+calcfee(units,buy,True)<=balance:break
                else:raise ValueError("No affordable lot")
                sell=total(z['levels'],units) if mode=='depth' else units*sale
                fee=calcfee(units,buy,True)+calcfee(units,sell,False)
                change=sell-buy-fee
                cash[mode]+=change
                row.update({mode+'_qty':units, mode+'_fee':round(fee,6),mode+'_net':round(change,6),mode+'_balance':round(cash[mode],6)})
            out.append(row)
    assert all(t==identical[0] for t in identical)
    save('paper_21dec.csv',out)
    (OUT/'fill_depth.json').write_text(json.dumps(levels,indent=2)+'\n',encoding='utf8')
    events=lines('data/paper/conductor_2026-12-21.jsonl')
    blocks={(r['t'],r['key']):r['why'] for r in events if r['event']=='rule_block'}
    funnel=[]
    for r in events:
        if r['event']!='entry_model': continue
        q=r['reading']
        funnel.append(dict(time=r['time'],source=r['book'],contract=r['key'],status=r['status'],action=q['action'],
            paths=q.get('paths'),target=q.get('reached'),recovered=q.get('cleared'),support=q.get('backing'),opposition=q.get('against'),
            reason=r['why'],upstream=blocks.get((r['t'],r['key']),'')))
    save('triggers_21dec.csv',funnel)
    assert len(funnel)==7 and sum(bool(r['upstream']) for r in funnel)==4
    return dict(fills_each=len(identical[0]),accounts=len(identical),opposing_turns=sum(r['event']=='opposing_turn' for r in events),
        vetoes=sum(r['event']=='entry_declined' for r in events),gross=b['conductor']['capital']-100000,
        net={k:round(v-100000,2) for k,v in cash.items()},last_event=events[-1]['time'])

def brier():
    rows=table('research/audits/doc152/walk_forward.csv')
    save('probability_marks.csv',rows)
    out={}
    for name,mask in [('all',lambda r:True),('paired',lambda r:r['old']!=''),('minute',lambda r:r['old']!='' and int(r['sec'])==60)]:
        rr=[r for r in rows if mask(r)]
        g=defaultdict(list)
        for r in rr:g[r['id']].append(r)
        one=dict(trades=len(g),marks=len(rr),days=len(set(r['day'] for r in rr)))
        for field in (['p','flat','reference'] if name=='all' else ['old','p']):
            one[field]=round(st.mean(st.mean((float(r[field])-float(r['y']))**2 for r in batch) for batch in g.values()),5)
        out[name]=one
    return out

def main():
    a,x=audit(149)
    b,y=audit(150)
    save('comparisons.csv',a+b)
    common=sorted(d for d,k in x if k=='conductor' and (d,k) in y)
    assert len(common)==41
    changes=[d for d in common if abs(float(x[d,'conductor']['touch'])-float(y[d,'conductor']['touch']))>.01]
    assert changes==['2026-11-03']
    archive=[r for r in table('research/audits/doc150/results/trades.csv') if r['day'] in common]
    tr=[r for r in archive if r['account']=='conductor']
    fields='day account n source contract entry_time exit_time hold_s entry exit ret_pct peak_pct qty reason touch_pnl bid sell_top sell_size depth_exit pressure_delay depth_issue'.split()
    save('selected_trades_150.csv',[{k:r[k] for k in fields} for r in archive if r['account'] in ('conductor','trial_plan_pressure')])
    assert len(tr)==237
    outcomes=dict(runners=sum(float(t['exit'])>=float(t['entry'])*1.2-1e-8 for t in tr),
        stalled=sum(float(t['touch_pnl'])<0 and float(t['peak_pct'])<3 for t in tr),
        over15m_losers=sum(float(t['touch_pnl'])<0 and float(t['hold_s'])>=900 for t in tr))
    freeze=read('research/audits/doc156/results/verification.json')
    report=dict(performance=[perf(18),perf(21)],journal=journal(),brier=brier(),baseline_changed=changes,
        outcomes=outcomes,doc156={k:freeze[k] for k in ('complete','expected','finished')})
    (OUT/'checks.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    for pattern in ('docs/14[89]_*.md','docs/15?_*.md','docs/16[01]_*.md','apex/static/insight*','apex/engine/summit*.*','apex/engine/weather*.py',
                    'research/design157/live_*.cjs','research/design157/observer_check.py','research/audits/doc15[06]/*.py',
                    'research/audits/doc15[34]/measurements.json','research/audits/doc15[34]/changes.diff','research/audits/doc152/fit.py',
                    'research/audits/doc152/paired.json','research/audits/doc151/interim*.csv','research/audits/doc155/first_three/*.csv',
                    'apex/engine/sidewatch*.py','apex/rules/nifty50*.csv','research/audits/doc150/results/*.csv'):
        sources.update(ROOT.glob(pattern))
    for p in ('run_apex.py apex/config.py apex/engine_main.py apex/feed_breeze.py apex/table.py apex/gateway.py apex/breadth_live.py '
              'apex/dashboard_anchors.py apex/option_swings.py apex/engine/alignment.py apex/engine/conductor.py apex/engine/flow.py '
              'apex/engine/dashboard_evidence.py apex/engine/council/summit_turn.py apex/engine/paper.py apex/engine/learning.py '
              'apex/static/app.js apex/static/index.html apex/static/panels.js apex/static/style.css').split():
        source(p)
    save('source_sha256.csv',[dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,
        sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(sources) if p.is_file()])
    print(json.dumps(report,indent=2))
if __name__=='__main__':
    main()
