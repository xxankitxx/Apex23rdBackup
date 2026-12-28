"""Reconcile the per-book fixed-order comparisons specified in Doc 207."""
import collections,statistics,sys,csv
from pathlib import Path
from shadow_orders import B, sf, ROOT, load_day, mark, money, policy, sources, require
from report205 import write
from shadow_map import mapping
D=collections.defaultdict
def rows(k):
    with (B/'tables'/('results_'+k+'.csv')).open(encoding='utf-8-sig')as stream:return list(csv.DictReader(stream))
def amounts(events):
    return [v[1] for v in events]
def daily_pair(name,d,a,b,orders,events,whole):
    left={v[0]:v for v in a['legs']};right={v[0]:v for v in b['legs']}
    moved=set(b['early']);denied=set(b['omitted']);signal=moved|denied
    effect={'avoidedLoss':0,'refusedWin':0,'earlierHelp':0,'earlierHurt':0,'lost20':0,'added20':0,'flipLoss':0}
    direct=0.;rest=0.;total=0.;hits=0
    for i in sorted(set(left)|set(right)):
        x=left.get(i);y=right.get(i)
        if x==y:continue
        original=x[1]if x else 0.;new=y[1]if y else 0.;delta=money(new-original)
        old20=bool(x and x[2]);new20=bool(y and y[2])
        effect['lost20']+=int(old20 and not new20)
        effect['added20']+=int(new20 and not old20)
        effect['flipLoss']+=int(original>0>new)
        total+=delta
        if i in denied:
            kind='refusal'
            effect['avoidedLoss']+=int(original<0)
            effect['refusedWin']+=int(original>0)
        elif i in moved and x and y and x[6:8]==y[6:8]:
            kind='earlier same exposure'
            effect['earlierHelp']+=int(delta>0)
            effect['earlierHurt']+=int(delta<0)
        elif i in moved:kind='earlier and changed exposure'
        else:kind='cash path'
        if kind in ('refusal','earlier same exposure'):direct+=delta
        else:rest+=delta
        hits+=1
        t=orders[i]
        events.append(dict(book=name,rule=b['rule'],day=d,order=i,whole=whole,kind=kind,key=t[0],source=t[4],
                    regime=t[3],at=t[1],baselineEnd=t[2],nativeReason=t[5],trigger=t[6],
                    baseQty=x[6] if x else None,baseNet=original if x else None,newQty=y[6] if y else None,
                    newNet=new if y else None,delta=delta,base20=old20,new20=new20,
                    baseBasis=x[4] if x else None,newBasis=y[4] if y else None,
                    earlyDecision=y[10] if y else None,actualEnd=y[9] if y else None))
    delta=money(b['net']-a['net'])
    require(money(total)==delta and money(rest+direct)==delta,'account path does not reconcile')
    return dict(book=name,day=d,whole=whole,rule=b['rule'],base=a['net'],net=b['net'],delta=delta,changed=int(bool(hits)),
        baseTr=a['closes'],trades=b['closes'],baseLoss=a['losses'],loss=b['losses'],base20=a['runners'],runners=b['runners'],
        baseRed=int(a['net']<0),red=int(b['net']<0),baseFees=a['fees'],fees=b['fees'],
        baseTouch=a['touch'],touch=b['touch'],sweepsOnly=int(not (a['touch'] or b['touch'])),
        baseStress=a['stressed'],stress=b['stressed'],acted=len(signal),direct=money(direct),cashPath=money(rest),**effect)

def summarize(rs):
    if not rs:return dict(days=0)
    x={k:money(sum(y[k] for y in rs)) for k in ('base','net','delta','baseFees','fees','baseStress','stress','direct','cashPath')}
    for k in 'changed baseTr trades baseLoss loss base20 runners baseRed red baseTouch touch sweepsOnly acted avoidedLoss refusedWin earlierHelp earlierHurt lost20 added20 flipLoss'.split():
        x[k]=sum(y[k]for y in rs)
    x.update(days=len(rs),better=sum(y['delta']>0 for y in rs),worse=sum(y['delta']<0 for y in rs),
        exBest=money(x['delta']-max(y['delta']for y in rs)),stressDelta=money(x['stress']-x['baseStress']),
        median=money(statistics.median(y['delta']for y in rs)),worstDelta=min(y['delta']for y in rs),
        lossChange=x['loss']-x['baseLoss'],redChange=x['red']-x['baseRed'],
        fullSweepDelta=money(sum(y['delta']for y in rs if y['sweepsOnly'])) if x['sweepsOnly'] else None,
        dates='|'.join(y['day']for y in rs))
    require(x['delta']==money(x['net']-x['base']),'total delta')
    return x
def eligible(x,expected):
    return x['days']*2>=expected and x['changed']>=3 and x['delta']>0 and x['stressDelta']>0 and x['lossChange']<0 and x['redChange']<=0 and x['runners']>=x['base20']
def qualify(name,candidates,meta):
    initial=[k for k,v in candidates.items()if eligible(v['early'],22)]
    proposed=sorted(initial,key=lambda k:(-candidates[k]['early']['delta'],k))[0]if initial else None
    state='no candidate qualified'
    if not any(v['early']['days']>=11 and v['later']['days']>=12 for v in candidates.values()):state='insufficient priced dates'
    elif not any(v['all'].get('baseTr')for v in candidates.values()):state='no priced entries'
    out=dict(book=name,**meta,selected=proposed,verdict=state)
    if proposed:
        z=candidates[proposed];later=z['later'];strict=z['laterStrict']
        ok=eligible(later,23)and later['exBest']>0 and strict.get('delta',0)>0
        out['verdict']='insufficient priced dates'if later['days']<12 else 'repeated improvement'if ok else 'failed later checks'
        for part in ('early','later','laterStrict','all'):
            for field in 'days changed delta lossChange redChange lost20 added20 stressDelta exBest'.split():
                out[part+'_'+field]=z[part].get(field)
    return out

def main():
    cov={x['day']:x for x in rows('coverage')};assert len(cov)==46
    days=sorted(d for d in cov if d!='2026-10-19');early=set(days[:22]);later=set(days[22:])
    tested=[d for d in sorted(cov)if cov[d]['verified']=='True' and (ROOT/(d+'.json.gz')).exists()]
    partial=len(tested)<46
    if not tested:raise RuntimeError('No verified days')
    if partial and '--partial'not in sys.argv:raise RuntimeError('Incomplete dates')
    nm=lambda k:'shadow_'+('preview_'if partial else '')+k
    maps=mapping(sf.read(sf.source(tested[0],cov[tested[0]]['run'])[1]))
    assert len(maps)==171
    expected=sources()
    variants=[k for k in policy.LABELS if k!=policy.BASE]
    daily=[];excluded=[];events=[];audit=[];catalog=D(list);reg=D(list)
    for i,d in enumerate(tested):
        mark('Reconciling changes for '+d,i,len(tested))
        obj=load_day(d);raw=cov[d];whole=raw['whole']=='True'
        assert obj['hashes']==expected and obj['rid']==raw['run']and obj['day']==d and set(obj['books'])==set(maps)
        source=sf.read(sf.paths(d)[1]);assert obj['frames']==source['framesSHA256'] and obj['paper']==source['inputs']['paper']
        def stamp(book):return dict(book=book,day=d,defect=d=='2026-10-19',whole=whole)
        for name,rec in obj['books'].items():
            native=rec['account']
            if rec.get('why'):
                excluded.append(dict(**stamp(name),rule='all',why=rec['why'],count=rec['original']));continue
            a=rec['rules'][policy.BASE]
            assert a['valid']
            audit.append(dict(**stamp(name),basis='account' if native else 'signal',original=rec['original'],**{k:a[k] for k in 'closes net fees wins losses touch runners compared matched'.split()},unaffordable=len(a['small'])))
            if d in days:
                for trade in a['legs']:
                    j,net,run,fees,basis=trade[:5]
                    reg[name,rec['orders'][j][3]or 'UNKNOWN'].append((d,net,run,basis,whole))
            for rule in variants:
                b=rec['rules'][rule]
                if not b['valid']:
                    excluded.append(dict(**stamp(name),rule=rule,why=b['why'],count=rec['original']));continue
                r=daily_pair(name,d,a,b,rec['orders'],events,whole)
                daily.append(r)
                if d in days:catalog[name,rule].append(r)
    comparisons=[];nominations=[]
    for name in maps:
        summaries={}
        for k in variants:
            rs=catalog[name,k]
            sets=dict(all=rs,early=[r for r in rs if r['day'] in early],later=[r for r in rs if r['day'] in later],
                laterStrict=[r for r in rs if r['day'] in later and r['whole']],strict=[r for r in rs if r['whole']])
            summaries[k]={part:summarize(v) for part,v in sets.items()}
            comparisons.extend(dict(book=name,rule=k,sample=part,**values)for part,values in summaries[k].items())
        if not partial:nominations.append(qualify(name,summaries,maps[name]))
    groups=[]
    for (name,regime),rs in sorted(reg.items()):
        ds=collections.Counter()
        for d,p,*_ in rs:ds[d]+=p
        groups.append(dict(book=name,regime=regime,dates=len(ds),trades=len(rs),net=money(sum(ds.values())),
            wins=sum(t[1]>0 for t in rs),losses=sum(t[1]<0 for t in rs),runners=sum(t[2]for t in rs),
            sweepBoth=sum(t[3]=='sweep/sweep' for t in rs),excludingBest=money(sum(ds.values())-max(ds.values()))if len(ds)>1 else None,
            strictNet=money(sum(t[1]for t in rs if t[4]))if any(t[4]for t in rs)else None))
    mark('Writing all book-level comparisons',len(tested),len(tested))
    for k,v in dict(comparison=comparisons,orders=events,coverage=audit,daily=daily,exclusions=excluded,regimes=groups,choices=nominations).items():
        write(nm(k),v,'book')
    print('verified tapes',len(tested),'priced baselines',len(audit),'excluded',len(excluded),'daily comparisons',len(daily))
    print('decisions',collections.Counter(r['verdict']for r in nominations))
    print('reprice match',sum(r['matched']for r in audit),sum(r['compared']for r in audit))
    print('reasons',collections.Counter(r['why'] for r in excluded))
if __name__=='__main__':main()
