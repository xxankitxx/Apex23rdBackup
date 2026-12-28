"""Order-ledger replay, isolated from both full engine output and any funded account."""
from pricing import *
POLICIES=('pair','pull_only','orb_trend','orb_aligned','orb_not_stretched','no_divergence',
          'floor_all','floor_quiet','four','four_rest','four_rest_regime','extra_trend','extra_aligned')
ALT={'four','four_rest','four_rest_regime','extra_trend','extra_aligned'}
FLOOR={'floor_all','floor_quiet'}

def choose(t,p,loss):
    book=t['book'];x=t['feature']
    if p=='four_rest' and loss[book]>=2:return 'two losses from source'
    if p=='four_rest_regime' and loss[book,reg(t)]>=2:return 'two losses in source and regime'
    if p=='pull_only' and book==ORB:return 'opening range disabled'
    if p=='orb_not_stretched' and book==ORB and x['opening'] is not None and x['opening']>=.5:return 'stretched at trigger'
    if p=='orb_trend' and book==ORB and reg(t) not in TREND:return 'opening range outside trend'
    if p=='orb_aligned' and book==ORB and not level(t):return 'opening range lacks aligned trend'
    if p=='no_divergence' and x['divergence']:return 'premium diverged over prior 60 seconds'
    if p=='extra_trend' and book not in PAIR and reg(t) not in TREND:return 'extra source outside trend'
    if p=='extra_aligned' and book not in PAIR and not level(t):return 'extra source lacks aligned trend'
    return None
def options(ts,p):
    names=FOUR if p in ALT else PAIR
    return sorted([x for x in ts if x['book']in names],key=lambda x:(at(x),names.index(x['book']),x['t_in']))
def estimate(ts,p,frames,d,source,stress=0,cache=None,ignore=frozenset()):
    events=[];cash=CASH;busy=-1;losers=Counter();valid=True;why='';tr=[]
    for t in options(ts,p):
        k=key(t)
        outcome=dict(day=d,source=source,policy=p,stress=stress,book=t['book'],id=t['id'],key=t['key'],
                     trigger=at(t),entry=t['t_in'],exit=t['t_out'],**t['feature'])
        if at(t)<busy:
            events.append(dict(outcome,decision='busy'));continue
        dec=choose(t,p,losers)
        if not dec and k in ignore:dec='placebo'
        if dec:
            events.append(dict(outcome,decision=dec));continue
        if at(t)>t['t_in'] or t['t_out']<t['t_in']:
            valid=False;why='time order';break
        # Missing prices invalidate the entire path, never turning an unpriced loss into a free pass.
        a,why=sale(t,frames,cash,d,stress,cache if p in FLOOR or p=='pair' and not stress else None)
        if a is None:
            events.append(dict(outcome,decision=why))
            if why=='unaffordable':continue
            valid=False;break
        busy=t['t_out'];changed=False
        if p in FLOOR and (p=='floor_all' or quiet(t)):
            guard=a['path']['guard']
            if guard:
                sec,price=guard;price*=1-stress
                busy=t['t_in']+sec
                a['sell']=round(price,7);a['net']=net(a['units'],a['buy'],price,d)
                a['gross']=round(a['units']*(price-a['buy']),2)
                a['returnPct']=round(100*a['net']/a['paid'],4)
                a['basis']=a['basis'].split('/')[0]+'/sweep';a['tOut']=busy;changed=True
        a['before']=cash;cash=round(cash+a['net'],2);a['after']=cash
        if a['net']<0:losers[t['book']]+=1;losers[t['book'],reg(t)]+=1
        events.append(dict(outcome,decision='floor exit' if changed else 'follow',**a))
        tr.append(a)
    return dict(day=d,source=source,policy=p,stress=stress,valid=valid,error=why if not valid else None,
               profit=round(cash-CASH,2) if valid else None,trades=len(tr),wins=sum(a['net']>0 for a in tr),
               losses=sum(a['net']<0 for a in tr),swept=sum(a['basis']=='sweep/sweep' for a in tr),events=events)

def summarize(day,outdir):
    orders,frames=load(day)
    trades=[];tests=[];standalone=[];signals={}
    for source in SOURCES:
        group=[t for t in orders if t['source']==source]
        if not group:continue
        # Precompute only for core books. Independent all-in return per published trade, never a combined balance.
        cache={}
        for t in group:
            f=t.get('feature',{})
            a,why=sale(t,frames,CASH,day,0,cache if t['book']in CORE else None)
            r=dict(day=day,source=source,book=t['book'],id=t['id'],key=t['key'],trigger=at(t),entry=t['t_in'],exit=t['t_out'],
                state=reg(t),side=t['rr'],align=aligned(t),expiry=t['expiry']==day,booked=t.get('net_rs'),sourceReason=t['reason'],
                grossPrint=round(100*(t['exit']/t['entry']-1),4) if t.get('entry')and t.get('exit') else None,
                missing=why,**f,**(a or {}))
            if a:
                adverse,_=sale(t,frames,CASH,day,.0025)
                r['stressPct']=adverse['returnPct'] if adverse else None
            trades.append(r)
        for stress in (0,.0025):
            for p in POLICIES:
                tests.append(estimate(group,p,frames,day,source,stress,cache))
        # Random refusals match the candidate's source-day rejection counts before occupancy.
        # Skip identity variants and never use subsequent returns to choose the daily count.
        for p in ['orb_trend','orb_aligned','orb_not_stretched','no_divergence','extra_trend','extra_aligned']:
            src=options(group,p);all_events=defaultdict(list);cut=Counter()
            for x in src:
                all_events[x['book']].append(key(x));cut[x['book']]+=int(bool(choose(x,p,Counter())))
            rng=random.Random('203/'+source+'/'+day+'/'+p)
            net_random=[];counts_random=[]
            parent='four' if p in ALT else 'pair'
            if any(0<cut[k]<len(v) for k,v in all_events.items()):
                for _ in range(250):
                    skip={key for k,v in all_events.items() for key in rng.sample(v,cut[k])}
                    r=estimate(group,parent,frames,day,source,0,None,skip)
                    net_random.append(r['profit']);counts_random.append(r['trades'])
            signals[source+'|'+p]=dict(removed=dict(cut),n={k:len(v)for k,v in all_events.items()},placebo=net_random,trades=counts_random)
    atomic(outdir/(day+'.json'),dict(orders=trades,policies=tests,thinning=signals))

def main():
    import psutil
    psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    outdir=B/'ledger';outdir.mkdir(exist_ok=True)
    eligible=sorted(d for d,x in read(B/'inventory.json').items() if x['eligible'])
    targets=[d for d in eligible if (F/(d+'.json')).exists() and not (outdir/(d+'.json')).exists()]
    if len(sys.argv)>1:targets=sys.argv[1:]
    for i,d in enumerate(targets,1):
        if (B/'stop').exists()and not (F/(d+'.json')).exists():break
        summarize(d,outdir)
        if os.getenv('CODEX_ACTIVITY_FILE'):atomic(Path(os.environ['CODEX_ACTIVITY_FILE']),dict(completed=i,total=len(targets),stage=d+' · candidate paths, costs and placebo controls'))
    print('account paths evaluated on',len(targets),'dates')
if __name__=='__main__':main()
