"""Matched follow-up tests specified after initial analysis. No engine or API calls."""
from report import *
from replay_power import PowerGate
import time

variants={
    'pair':PAIR,'four':FOUR,'four_rest':FOUR,
    'pair_rest':PAIR,'leader_rest':PAIR+[LEAD],
    'leader_limit':PAIR+[LEAD],'aligned_limit':PAIR+[LEAD],
    'aligned':PAIR+[LEAD],'range_leader':PAIR+[LEAD],'warm_leader':PAIR+[LEAD],
    'orb_no_range':PAIR,'orb_no_range_exhaustion':PAIR,
}
def change_rule(tag, t, losses):
    k=t['book']
    if (tag in ('four_rest','pair_rest','leader_rest') or (k==LEAD and tag in ('leader_limit','aligned_limit'))) and losses[k]>=2:
        return 'second loss already closed'
    if k==LEAD:
        if tag in ('aligned_limit','aligned') and not level(t):return 'leader outside aligned trend'
        if tag=='range_leader' and reg(t)!='RANGE':return 'leader outside range'
        if tag=='warm_leader' and reg(t)!='WARMING':return 'leader other than warming'
    if k==ORB and tag.startswith('orb_no') and (reg(t)=='RANGE' or reg(t)=='EXHAUSTION' and tag.endswith('exhaustion')):
        return 'opening range context'
def path(group,frames,day,tag,source,stress):
    names=variants[tag];orders=[t for t in group if t['book'] in names]
    orders.sort(key=lambda t:(at(t),names.index(t['book']),t['t_in']))
    losers=Counter();cash=CASH;until=-1;ev=[];valid=True;err=None
    for t in orders:
        k=t['book'];e=dict(day=day,source=source,policy=tag,book=k,entry=t['t_in'],trigger=at(t),state=reg(t),
           key=t['key'],side=t['rr'],priorLosses=losers[k],atCash=cash if at(t)>=until else None)
        if at(t)<until:ev.append(dict(e,decision='busy'));continue
        reason=change_rule(tag,t,losers)
        if reason:ev.append(dict(e,decision=reason));continue
        assert at(t)<=t['t_in']<=t['t_out']
        a,why=sale(t,frames,cash,day,stress)
        if a is None:
            ev.append(dict(e,decision=why))
            if why=='unaffordable':continue
            valid=False;err=why;break
        until=a['tOut']
        if a['net']<0:losers[k]+=1
        cash=round(cash+a['net'],2)
        ev.append(dict(e,decision='admit',after=cash,**a))
    trades=[x for x in ev if x['decision']=='admit']
    return dict(day=day,source=source,policy=tag,stress=stress,valid=valid,error=err,
        profit=round(cash-CASH,2) if valid else None,trades=len(trades),wins=sum(x['net']>0 for x in trades),
        losses=sum(x['net']<0 for x in trades),swept=sum(x['basis']=='sweep/sweep' for x in trades),events=ev)

def main():
    gate=PowerGate()
    psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    coverage=read(B/'coverage.json')
    dates=sorted(d for d in coverage if d!='2026-10-19')
    complete=[];cache=defaultdict(dict);daily=[];decisions=[];diff=[];compare_rows=[];verified=0
    prior={(r['day'],r['source'],float(r['stress'])):r for r in csv.DictReader(open(OUT/'exploratory_daily.csv',encoding='utf-8-sig')) if r['policy']=='ts_c20_9y_align'}
    for i,d in enumerate(dates,1):
        while not gate.ready():
            if os.environ.get('CODEX_ACTIVITY_FILE'):atomic(Path(os.environ['CODEX_ACTIVITY_FILE']),dict(completed=i-1,total=len(dates),stage=gate.reason))
            time.sleep(2)
        if quality(d)['whole']:complete.append(d)
        ts,fr=load(d);original=read(B/'ledger'/(d+'.json'))
        for src in SOURCES:
            if src not in coverage[d]:continue
            registry=coverage[d][src]['books']
            group=[x for x in ts if x['source']==src and x['book'] in FOUR]
            for tag,names in variants.items():
                if any(k not in registry or any(registry[k][1:]) for k in names):continue
                needs=LEAD if tag in ('aligned_limit','aligned','range_leader','warm_leader') else ORB if tag.startswith('orb_no') else None
                if needs and any(reg(x)=='MISSING'for x in group if x['book']==needs):continue
                for stress in (0,.0025):
                    obj=path(group,fr,d,tag,src,stress)
                    if tag in ('pair','four','four_rest'):
                        ref=next((x for x in original['policies']if x['source']==src and x['policy']==tag and x['stress']==stress),None)
                        if ref:
                            assert all(obj[k]==ref[k]for k in ('valid','trades','profit','losses','swept'))
                            verified+=1
                    if tag=='aligned':
                        ref=prior[d,src,stress]
                        assert str(obj['profit'] if obj['valid'] else '')==ref['profit'] and obj['trades']==int(ref['trades'])
                        verified+=1
                    cache[src,stress][d,tag]=obj
                    daily.append({k:v for k,v in obj.items()if k!='events'})
                    if not stress:decisions.extend(obj['events'])
        if os.environ.get('CODEX_ACTIVITY_FILE'):atomic(Path(os.environ['CODEX_ACTIVITY_FILE']),dict(completed=i,total=len(dates),stage=d+' · accounting and membership tests'))
        del fr,ts,original
    for (src,stress),data in cache.items():
        for tag in variants:
            baselines=['pair']
            if tag not in ('pair','four','four_rest'):baselines+=['four_rest']
            if tag=='four_rest':baselines.append('four')
            if tag=='aligned_limit':baselines.append('aligned')
            for base in baselines:
                for label,ds in [('all',dates),('unbroken',complete),('december',[d for d in dates if d>='2026-12-01']),
                    ('omit_two',[d for d in dates if d not in ('2026-11-17','2026-12-08')])]:
                    row=compare(data,base,tag,ds,src,stress)
                    if not row:continue
                    effect=Counter()
                    for d in ds:
                        left=data.get((d,base));right=data.get((d,tag))
                        if left and right and left['valid'] and right['valid']:
                            dec=differences(left,right)
                            assert abs(dec['avoidedNet']+dec['newNet']+dec['sharedNet']-right['profit']+left['profit'])<.02
                            effect.update(dec)
                            if label=='all':diff.append(dict(day=d,source=src,base=base,policy=tag,stress=stress,**dec))
                    compare_rows.append(dict(row,sample=label,**{k:round(v,2)for k,v in effect.items()}))
    table('shadow_daily',daily);table('shadow_decisions',decisions);table('shadow_comparison',compare_rows);table('shadow_effects',diff)
    print('reconciled',verified,'reference paths across',len(dates),'dates,',len(daily),'day policies')

if __name__=='__main__':main()
