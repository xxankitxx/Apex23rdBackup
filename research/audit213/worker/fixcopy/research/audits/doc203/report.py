"""Block-by-date comparisons, no cross-lane pooling. Only verified private outputs are read."""
from ledger import *
import psutil
OUT=B/'tables'
def table(name,rows):
    rows=list(rows)
    if not rows:return
    fields=list(dict.fromkeys(k for r in rows for k in r))
    OUT.mkdir(exist_ok=True);tmp=OUT/(name+'.tmp')
    with tmp.open('w',newline='',encoding='utf-8-sig')as o:
        w=csv.DictWriter(o,fieldnames=fields)
        w.writeheader();w.writerows(rows)
    tmp.replace(OUT/(name+'.csv'))
def summ(z):
    return round(sum(z),2)
def med(z):return round(stats.median(z),3)if z else None
def mean(z):return round(stats.mean(z),4)if z else None
def quality(d):
    rec=read(F/(d+'.json'))
    # Content defects are marked. A separate sensitivity excludes interrupted and backwards sessions.
    return dict(day=d,parts=len(rec['parts']),packets=rec['packets'],knownDefect=d=='2026-10-19',
       badParts=sum(int(bool(p['damage']))for p in rec['parts']),clockBack=rec['backwards'],largestGap=round(rec['widest'],2),
       gapsAbove5s=rec['gapsOver5s'],afterTape=rec['afterTape'],start=ist(rec['first']/1e9),end=ist(rec['last']/1e9),
       whole=(not any(p['damage']for p in rec['parts']) and not rec['backwards']and d!='2026-10-19' and
           ist(rec['first']/1e9)<='09:15:00' and ist(rec['last']/1e9)>='15:30:00' and rec['widest']<=60))
def ist(t):return datetime.datetime.fromtimestamp(t,datetime.timezone(datetime.timedelta(hours=5,minutes=30))).strftime('%H:%M:%S')
def interval(z,repeat=2500):
    if not z or len(z)<3:return None,None
    rng=random.Random('203 paired days')
    pts=sorted(sum(rng.choices(z,k=len(z))) for _ in range(repeat))
    return round(pts[round(.025*repeat)],2),round(pts[round(.975*repeat)-1],2)
def dd(vals):
    cumul=peak=draw=0
    for v in vals:
        cumul+=v;peak=max(cumul,peak);draw=min(draw,cumul-peak)
    return round(draw,2)
def statsrows(ordered):
    net=[r['profit']for r in ordered];tr=sum(r['trades']for r in ordered); loss=sum(r['losses']for r in ordered)
    return dict(net=summ(net),avgDay=mean(net),green=sum(x>0 for x in net),red=sum(x<0 for x in net),
              quiet=sum(r['trades']==0 for r in ordered),trades=tr,wins=sum(r['wins']for r in ordered),
              losses=loss,lossPct=round(100*loss/tr,2) if tr else None,median=med(net),worst=min(net) if net else None,
              drawdown=dd(net),best=max(net) if net else None,bothSweep=sum(x['swept']for x in ordered))
def compare(data,a,b,dates,source='',stress=0):
    keys=[d for d in sorted(dates)if (d,a)in data and (d,b)in data and data[d,a]['valid'] and data[d,b]['valid']]
    if not keys:return None
    orig=[data[d,a]for d in keys];trial=[data[d,b]for d in keys]
    m=statsrows(orig);v=statsrows(trial)
    delta=[round(y['profit']-x['profit'],2)for x,y in zip(orig,trial)]
    lower,upper=interval(delta)
    n=len(delta);mid=n//2
    results=dict(source=source,stress=stress,base=a,variant=b,days=n,fromDay=keys[0],lastDay=keys[-1],**v,
            baseNet=m['net'],baseRed=m['red'],baseLoss=m['losses'],baseTr=m['trades'],
            delta=summ(delta),lossChange=v['losses']-m['losses'],redChange=v['red']-m['red'],tradeChange=v['trades']-m['trades'],
            better=sum(t>.001 for t in delta),worse=sum(t<-.001 for t in delta),
            medianGain=med(delta),bestGainDay=keys[delta.index(max(delta))],bestGain=max(delta),exBest=summ(delta)-max(delta),
            first=summ(delta[:mid]),second=summ(delta[mid:]),lastHalfFrom=keys[mid],CI025=lower,CI975=upper)
    results['exBest']=round(results['exBest'],2)
    return results
def eventkey(t):return (t['book'],t['key'],round(t['entry'],5))
def differences(a,b):
    def fill(r):return {eventkey(t):t for t in r['events']if t.get('net')is not None}
    x=fill(a);y=fill(b)
    gone=[x[k]for k in x if k not in y];new=[y[k]for k in y if k not in x];both=[k for k in x if k in y]
    return dict(gone=len(gone),avoidedLosers=sum(t['net']<0 for t in gone),skippedWinners=sum(t['net']>0 for t in gone),
            skipped20=sum(t['returnPct']>=20 for t in gone),avoidedNet=-summ(t['net']for t in gone),
            new=len(new),newWinners=sum(t['net']>0 for t in new),newLosses=sum(t['net']<0 for t in new),
            newNet=summ(t['net'] for t in new),shared=len(both),sharedNet=summ(y[k]['net']-x[k]['net']for k in both),
            earlierExits=sum(y[k]['tOut']<x[k]['tOut']for k in both),
            cut20=sum(x[k]['returnPct']>=20 and y[k]['returnPct']<20 for k in both))
def bookrows(roll):
    for (src,book,factor,part),tr in sorted(roll.items()):
        t=[i for i in tr if not i['missing']]
        if not t:continue
        values=[x['returnPct']for x in t]
        ddays=defaultdict(list)
        for x in t:ddays[x['day']].append(x['returnPct'])
        dates=sorted(ddays); split=len(dates)//2; best=max(dates,key=lambda d:sum(ddays[d]))
        yield dict(source=src,book=book,factor=factor,group=part,signalDays=len(dates),signals=len(tr),priced=len(t),
            lost=sum(i<0 for i in values),lossPct=round(100*sum(i<0 for i in values)/len(values),2),runners20=sum(i>=20 for i in values),
            avg=mean(values),med=med(values),best=max(values),worst=min(values),stress=mean([x['stressPct']for x in t if x['stressPct']is not None]),
            first=mean([v for d in dates[:split]for v in ddays[d]]),second=mean([v for d in dates[split:]for v in ddays[d]]),
            topDay=best,exBest=mean([v for d in dates if d!=best for v in ddays[d]]),
            depthTrades=sum(x['basis']=='sweep/sweep' for x in t),depthMean=mean([x['returnPct']for x in t if x['basis']=='sweep/sweep']),
            posDays=sum(sum(v)>0 for v in ddays.values()))
def main():
    coverage=read(B/'coverage.json');cuts={};stats={};candidates={};roll=defaultdict(list)
    bookDays=[];checks=[];paths=[];all_events=[];universe=defaultdict(set)
    for p in sorted((B/'ledger').glob('????-??-??.json')):
        day=p.stem;record=read(p);flag=quality(day);checks.append(flag)
        assert [f['sha256'] for f in read(F/(day+'.json'))['parts']]
        for s in SOURCES:
            if s not in coverage[day]:continue
            registered=coverage[day][s]['books'];orders=[o for o in record['orders']if o['source']==s]
            got=Counter(t['book']for t in orders)
            assert all(n-bad==got[k]for k,(n,bad,op)in registered.items()),day
            if s=='recorded' and not orders:continue
            def valid(names):return all(k in registered and not any(registered[k][1:]) for k in names)
            flags=flag.copy()
            flags.update(source=s,pair=valid(PAIR),four=valid(FOUR),orders=len(orders),priced=sum(not x['missing']for x in orders),
              diffAsk=sum(abs(x.get('askError')or 0)>.011 for x in orders),diffBid=sum(abs(x.get('bidError')or 0)>.011 for x in orders),
              touch=sum('touch'in x.get('basis','') for x in orders),swept=sum(x.get('basis')=='sweep/sweep' for x in orders))
            bookDays.append(flags)
            if flag['knownDefect']:continue
            for x in orders:
                k=x['book'];r=x['state']
                if not valid([k]):continue
                if k in CORE:paths.append({**{a:v for a,v in x.items() if a!='path'},**{a:v for a,v in x.get('path',{}).items() if a!='checkpoints'}})
                universe[s,k].add((day,x['key'],round(x['entry'],1)))
                for fac,part in [('all','all'),('regime',r),('agreement',str(x['align'])),('expiry',str(x['expiry']))]:
                    roll[s,k,fac,part].append(x)
            for x in record['policies']:
                if x['source']!=s or not valid(FOUR if x['policy'] in ALT else PAIR):continue
                # Older archives predate signed trigger photographs. Exclude an untestable rule
                # rather than crediting its rejection of every unknown candidate.
                p=x['policy']
                members=FOUR if p in ALT else PAIR
                rows=[o for o in orders if o['book'] in members]
                if p in ('orb_trend','orb_aligned','extra_trend','extra_aligned','floor_quiet','four_rest_regime'):
                    impacted=[o for o in rows if (o['book']==ORB if p.startswith('orb_')else o['book'] not in PAIR if p.startswith('extra_')else True)]
                    if any(o['state']=='MISSING' for o in impacted):continue
                if p=='no_divergence' and any(o['bid60'] is None or o['fut60'] is None for o in rows):continue
                if x['stress']==0:
                    for e in x['events']:all_events.append({k:v for k,v in e.items() if k!='path'})
                candidates[s,x['stress'],day,x['policy']]=x
            for k,val in record['thinning'].items():cuts[day,k]=val
    table('tape_quality',checks);table('order_coverage',bookDays);table('book_regimes',bookrows(roll))
    table('source_legs',paths);table('alternative_decisions',all_events)
    table('alternative_daily',({k:v for k,v in x.items() if k!='events'}for x in candidates.values()))
    common=[f['day']for f in checks if not f['knownDefect']];unbroken=[f['day']for f in checks if f['whole']]
    comparisons=[];placebo=[];ddiff=[]
    for s in SOURCES:
        for stress in (0,.0025):
            a={(d,k):r for (o,c,d,k),r in candidates.items()if o==s and stress==c}
            for p in POLICIES:
                benchmarks=['pair']+(['four']if p in ALT and p!='four'else [])
                for baseline in benchmarks:
                    for label,dates in [('all',common),('unbroken',unbroken)]:
                        v=compare(a,baseline,p,dates,s,stress)
                        if not v:continue
                        comparison=Counter()
                        for d in dates:
                            if (d,p) not in a or (d,baseline) not in a:continue
                            x,y=a[d,baseline],a[d,p]
                            if not x['valid'] or not y['valid']:continue
                            diff=differences(x,y);comparison.update(diff)
                            assert abs(diff['avoidedNet']+diff['newNet']+diff['sharedNet']-(y['profit']-x['profit']))<.02
                            if label=='all':ddiff.append(dict(source=s,stress=stress,day=d,base=baseline,policy=p,**diff))
                        comparisons.append(dict(v,sample=label,**{k:round(n,2) for k,n in comparison.items()}))
                    if stress or baseline!=('four' if p in ALT else 'pair'):continue
                    observed=0;sim=[0]*250;distinct=0;dates=0
                    for d in common:
                        x=cuts.get((d,s+'|'+p))
                        if not x or not x['placebo'] or not a.get((d,p),{}).get('valid')or None in x['placebo']:continue
                        observed+=a[d,p]['profit'];dates+=1
                        distinct+=int(len(set(x['placebo']))>1)
                        sim=[i+j for i,j in zip(sim,x['placebo'])]
                    if dates:
                        placebo.append(dict(source=s,policy=p,informative=distinct,days=dates,observed=round(observed,2),placeboMedian=med(sim),delta=round(observed-stats_median(sim),2),atLeast=sum(v>=observed-.005 for v in sim),draws=len(sim)))
    table('alternative_comparison',comparisons);table('effects',ddiff);table('matched_thinning',placebo)
    overlap=[]
    for s in SOURCES:
        for (src,b1),left in universe.items():
            if s!=src:continue
            for b2 in CORE:
                if b1==b2:continue
                right=universe.get((s,b2),set())
                if right:overlap.append(dict(source=s,book=b1,other=b2,left=len(left),right=len(right),both=len(left&right),jaccard=round(len(left&right)/len(left|right),4)))
    table('overlap',overlap)
    print('Tabulated',len(checks),'dates',len(roll),'regime groups',len(comparisons),'policy comparisons')
def stats_median(x):return stats.median(x)
if __name__=='__main__':
    psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    main()
