"""Supplement to Doc 207. Separate source by trigger regime, trained only on earlier sessions.
Diagnostic fixed-order experiment. Does not change the six predeclared comparisons.
"""
from collections import defaultdict
import statistics
import shadow_orders as sim
import shadow_report as rep
import pricing
from shadow_frames import ns
from report205 import money,write
CODE='past_weakness'
def cell(name,t):
    signal=t.get('signal_trig') or {}
    rg=signal.get('regime') if t.get('trigger_t') else None
    return (name,t.get('src') or name,rg) if rg else None
def history(items):
    # Each date gets one vote. A single large loser is insufficient.
    xs=[x for d,x in items]
    n=len(xs);red=sum(x<0 for x in xs)
    weak=n>=4 and 4*red>=3*n and sum(xs)-min(xs)<0
    return weak,n,red,round(statistics.mean(xs),4) if xs else None
def confirm(t,frames):
    # Restore original decision if evidence is missing.
    if not t.get('trigger_t') or t.get('rr') not in ('CE','PE'):return None
    at=ns(t['trigger_t']);k=t['key']
    f,g=(frames.get((at-n*10**9,k))for n in (30,0))
    a,b=pricing.quote(f),pricing.quote(g)
    u,v=pricing.future(f),pricing.future(g)
    if not (a and b and u and v and u>0 and v>0):return None
    side=1 if t['rr']=='CE' else -1
    return side*(v-u)>0 and b['bid']>a['ask']
def train_day(name,raw,funded):
    cells=defaultdict(list)
    for x in funded['legs']:
        ident=cell(name,raw[x[0]])
        if ident:
            ret=100*x[1]/(x[6]*x[7])
            cells[ident].append(min(20,max(-20,ret)))
    return {k:statistics.mean(vals)for k,vals in cells.items()}
def run():
    b=sim.B
    cov={r['day']:r for r in rep.rows('coverage')}
    tapes=sim.sf.read(b/'tapes.json')
    dates=sorted(d for d in tapes if d!='2026-10-19')
    assert len(dates)==45 and all(cov[d]['verified']=='True' for d in dates)
    reports=[];daily=[];changes=[];checks=[];prior=defaultdict(list);excluded=[]
    per=defaultdict(list); attempted=[];signs=[]
    for i,d in enumerate(dates):
        sim.mark('Using only earlier outcomes for '+d,i,len(dates))
        body=sim.load_day(d);rid=cov[d]['run'];assert body['rid']==rid
        good=cov[d]['whole']=='True'
        paper=sim.sf.read(sim.sf.source(d,rid)[1]);frames,meta=sim.frames_for(d,rid,tapes[d])
        assert body['hashes']==sim.sources() and body['frames']==meta['framesSHA256']
        learned={}
        for name,o in body['books'].items():
            raw=paper[name]
            for side in raw.get('orb_done')or[]:
                right='CE' if side>0 else 'PE'
                bought=[t for t in raw['trades'] if t.get('rr')==right]
                open_side=(raw.get('pos')or{}).get('rr')==right
                attempted.append(dict(day=d,book=name,right=right,closes=len(bought),open=open_side,
                    consumedWithNoPurchase=not bought and not open_side))
            for j,t in enumerate(raw['trades']):
                if not t.get('true_fill') or t.get('unpriced') or t.get('adjustment'):continue
                if (t['pnl_rs']<0)!=(t['net_rs']<0):
                    signs.append(dict(day=d,book=name,order=j,source=t.get('src'),key=t['key'],at=t['time_in'],
                        raw=t['pnl_rs'],net=t['net_rs'],fees=t['fees_rs'],reason=t.get('reason')))
            if o.get('why'):
                excluded.append(dict(day=d,book=name,reason=o['why']));continue
            a=o['rules']['base'];assert a['valid']
            orders=raw['trades']
            inputs=[];veto=0
            for j,t in enumerate(orders):
                ident=cell(name,t);skip=False
                if ident and prior.get(ident):
                    assert prior[ident][-1][0]<d
                    weak,n,red,avg=history(prior[ident])
                    if weak:
                        ok=confirm(t,frames);skip=ok is False
                        checks.append(dict(day=d,book=name,source=ident[1],regime=ident[2],start=t['time_in'],order=j,
                            lastKnown=prior[ident][-1][0],dates=n,losingDates=red,priorMeanPct=avg,skip=skip,
                            evidence='missing' if ok is None else 'both confirmed' if ok else 'confirmation failed'))
                veto+=int(skip)
                left,x=sim.at(t,frames,'in');right,y=sim.at(t,frames,'out')
                inputs.append((t,{CODE:skip},left,right,x,y))
            learned.update(train_day(name,orders,a))
            variant=sim.account(d,name,raw,inputs,frames,CODE)if veto else dict(a,rule=CODE)
            if not variant['valid']:
                excluded.append(dict(day=d,book=name,reason=variant['why']));continue
            r=rep.daily_pair(name,d,a,variant,o['orders'],changes,good)
            daily.append(r);per[name].append(r)
        for k,ret in learned.items():prior[k].append((d,ret))
        del paper,frames
    for name in sorted(body['books']):
        for sample,ds in [('all',dates),('early',dates[:22]),('later',dates[22:]),('strict',[d for d in dates if cov[d]['whole']=='True'])]:
            reports.append(dict(book=name,sample=sample,**rep.summarize([r for r in per[name] if r['day'] in ds])))
    for key,v in dict(summary=reports,daily=daily,orders=changes,checks=checks,exclusions=excluded,orb=attempted,loss_sign=signs).items():
        write('context_'+key,v,'book')
    sim.mark('Checked prior dates and every updated account',len(dates),len(dates))
    print('Book-day paths',len(daily),'weak-cell signals',len(checks),'refused',sum(r['skip'] for r in checks),'exclusions',len(excluded))
if __name__=='__main__':run()
