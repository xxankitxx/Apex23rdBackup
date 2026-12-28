"""Exploratory, anchored walk-forward comparison on source order streams.
Registration is in docs/203_EXPLORATORY_CONTROLS_26DEC.md.
"""
from report import *
import time
EXTRA=[LEAD,BRK,'spot_pb45']
VAR=['pair','four','global','context','stall','stall_quiet','fade','fade_quiet']+[
    k+rule for k in EXTRA for rule in ('_add','_align')]
def robust(vals):
    if len(vals)<2:return None
    return (sum(vals)-max(vals))/(len(vals)-1)
class History:
    def __init__(self):
        self.returns=defaultdict(list);self.last=''
    def add(self,d,rows):
        assert d>self.last
        tmp=defaultdict(list)
        for x in rows:
            if x.get('missing')or x['book'] not in EXTRA:continue
            r=min(15.,max(-15.,x['returnPct']))
            for group in {'ALL',x['state']}:tmp[(x['book'],group)].append(r)
        for k,v in tmp.items():
            self.returns[k].append(sum(v)/len(v))
        self.last=d
    def grade(self,k,state,d):
        assert d>self.last
        hist=self.returns[k,'ALL'];cond=self.returns[k,state]
        g=robust(hist);c=robust(cond)
        shrunk=((len(cond)-1)*c+3*g)/(len(cond)+2)if c is not None and g is not None else None
        return dict(prior=len(hist),cell=len(cond),pooled=g,conditional=c,shrunk=shrunk,
          passAll=len(hist)>=5 and g>0,passCell=len(cond)>=3 and state!='MISSING' and shrunk is not None and shrunk>0,
          trainedTo=self.last)
def books(p):
    if p in ('four','context','global'):return FOUR
    if p.endswith(('_add','_align')):return PAIR+[p.rsplit('_',1)[0]]
    return PAIR

def intervention(t,q,px,d,frames):
    ways={}; start=ns(t['t_in']);k=t['key'];end=ns(t['t_out'])
    total=min(24000,(end-start)//10**9)
    def fr(sec):return frames.get((start+sec*10**9,k))
    def sell_after(sec):
        for j in range(sec+1,min(total,sec+5)+1):
            ask=quote(fr(j))
            if not ask or min(ask['td'],ask['ts'])<=start+sec*10**9:continue
            value=sweep(ask,q,False,t['t_in']+sec)
            if value:return [j,value]
        return False
    f0=future(fr(0));side=1 if t['rr']=='CE' else -1
    count=0;peak=-1e9
    for sec in range(1,total+1):
        snap=fr(sec);x=quote(snap)
        val=sweep(x,q,False,t['t_in'])
        if val is None:continue
        r=net(q,px,val,d)*100/(q*px)
        count+=1;peak=max(peak,r)
        if sec==300 and count>=240 and peak<=0 and r<0:
            f=future(snap)
            if f0 and f and side*(f-f0)<0:ways['stall']=sell_after(sec)
        if peak>=10 and r<peak/2 and 'fade'not in ways and sec>=60:
            f=future(snap);earlier=future(fr(sec-60))
            if f and earlier and side*(f-earlier)<0:ways['fade']=sell_after(sec)
    return ways
def run(d,source,policy,rows,frames,history,cache,stress):
    pool=books(policy)
    ts=sorted([t for t in rows if t['book'] in pool],key=lambda t:(at(t),pool.index(t['book']),t['t_in']))
    cash=CASH;ev=[];busy=0;valid=True;why=None
    for t in ts:
        k=t['book'];state=reg(t)
        e=dict(day=d,source=source,policy=policy,stress=stress,book=k,key=t['key'],side=t['rr'],trigger=at(t),entry=t['t_in'],
            state=state,exit=t['t_out'],align=aligned(t),id=t['id'])
        if at(t)<busy:ev.append(dict(e,decision='busy'));continue
        if k not in PAIR:
            if policy.endswith('_align') and not level(t):
                ev.append(dict(e,decision='not aligned'));continue
            if policy in ('global','context'):
                stats=history.grade(k,state,d);e.update(stats)
                if not stats['passAll'] or policy=='context' and not stats['passCell']:
                    ev.append(dict(e,decision='history'));continue
        if at(t)>t['t_in'] or t['t_out']<t['t_in']:
            valid=False;why='time order';break
        a,why=sale(t,frames,cash,d,stress)
        if not a:
            ev.append(dict(e,decision=why))
            if why=='unaffordable':continue
            valid=False;break
        busy=t['t_out'];decision='follow'
        if policy.startswith(('stall','fade')) and (not policy.endswith('quiet')or quiet(t)):
            tag=(key(t),t['t_out'],a['units'],a['buy'])
            if tag not in cache:cache[tag]=intervention(t,a['units'],a['buy'],d,frames)
            signal=cache[tag].get(policy.split('_')[0])
            if signal is False:e['noNextBid']=True
            if signal:
                delay,bid=signal;busy=t['t_in']+delay;bid*=1-stress
                assert busy<=t['t_out']+.000001
                a.update(tOut=busy,sell=round(bid,7),net=net(a['units'],a['buy'],bid,d),basis=a['basis'].split('/')[0]+'/sweep',
                  gross=round(a['units']*(bid-a['buy']),2))
                a['returnPct']=round(100*a['net']/a['paid'],4);decision='sell'
        a['before']=cash;cash=round(cash+a['net'],2);a['after']=cash
        ev.append(dict(e,decision=decision,**a))
    tr=[a for a in ev if 'net'in a]
    return dict(day=d,source=source,policy=policy,stress=stress,valid=valid,error=why if not valid else None,
                profit=round(cash-CASH,2) if valid else None,trades=len(tr),wins=sum(a['net']>0 for a in tr),losses=sum(a['net']<0 for a in tr),
                swept=sum(a['basis']=='sweep/sweep'for a in tr),events=ev)
def main():
    psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    registry=read(B/'coverage.json')
    dates=[d for d in sorted(registry)if d!='2026-10-19' and (B/'ledger'/(d+'.json')).exists()]
    results=[];diff=[];detailed=[];daystats=[];hist={s:History()for s in SOURCES}
    bucket=defaultdict(dict);unbroken=set();unavailable=[]
    for i,d in enumerate(dates,1):
        data=read(B/'ledger'/(d+'.json'))
        scan=read(F/(d+'.json'))
        assert not any('WinError' in str(p['damage'])for p in scan['parts'])
        ok=quality(d)['whole']
        if ok:unbroken.add(d)
        orders,frames=load(d);cache={}
        for src in SOURCES:
            if src not in registry[d]:continue
            regis=registry[d][src]['books']
            inputs=[x for x in orders if x['source']==src and x['book']in CORE]
            scored=[x for x in data['orders']if x['source']==src and x['book']in EXTRA]
            for p in VAR:
                keys=books(p)
                no=[k for k in keys if k not in regis or any(regis[k][1:])]
                if no:unavailable.append(dict(day=d,source=src,policy=p,reason='book '+str(no)));continue
                if p.endswith(('_align','_quiet'))or p=='context':
                    applicable=PAIR if p.endswith('quiet')else keys[2:]
                    if any(reg(x)=='MISSING' for x in inputs if x['book']in applicable):
                        unavailable.append(dict(day=d,source=src,policy=p,reason='missing trigger regime'));continue
                for stress in (0,.0025):
                    case=run(d,src,p,inputs,frames,hist[src],cache,stress)
                    if p in ('pair','four'):
                        orig=next((x for x in data['policies']if x['source']==src and x['stress']==stress and x['policy']==p),None)
                        if orig:assert orig['profit']==case['profit'] and orig['trades']==case['trades'],(d,src,p)
                    bucket[src,stress][d,p]=case
                    if not stress:detailed.extend(case['events'])
                    daystats.append({k:v for k,v in case.items()if k!='events'})
            # Only past days, one average per trigger regime. Remove defective and visibly interrupted training days.
            if not any(k['damage']for k in scan['parts']) and not scan['backwards'] and scan['widest']<=60:hist[src].add(d,scored)
        del frames,data,orders,cache
        if os.environ.get('CODEX_ACTIVITY_FILE'):atomic(Path(os.environ['CODEX_ACTIVITY_FILE']),dict(completed=i,total=len(dates),stage=d+' · learning only from earlier sessions'))
    for (src,stress),groups in bucket.items():
        for p in VAR:
            against=['pair']
            if p.endswith('_align'):against.append(p[:-6]+'_add')
            if p in ('global','context'):against.append('four')
            if p=='context':against.append('global')
            for base in against:
                for sample,ds in [('all',dates),('unbroken',unbroken),('december',[d for d in dates if d>='2026-12-01'])]:
                    v=compare(groups,base,p,ds,src,stress)
                    if not v:continue
                    total=Counter()
                    for d in sorted(ds):
                        x=groups.get((d,base));y=groups.get((d,p))
                        if not x or not y or not x['valid']or not y['valid']:continue
                        a=differences(x,y);total.update(a)
                        assert abs(a['newNet']+a['sharedNet']+a['avoidedNet']-y['profit']+x['profit'])<.02
                        if sample=='all':diff.append(dict(source=src,stress=stress,day=d,base=base,policy=p,**a))
                    results.append(dict(v,sample=sample,**{k:round(n,2) for k,n in total.items()}))
    table('exploratory_daily',daystats);table('exploratory_events',detailed);table('exploratory_impact',diff)
    table('exploratory_comparison',results);table('exploratory_skipped',unavailable)
    print('Screened',len(dates),'dates',len(results),'contrasts incl. stress tests')
if __name__=='__main__':main()
