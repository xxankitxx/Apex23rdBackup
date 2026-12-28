"""Reconcile day tables, capture quote quality and the coverage behind the published numbers."""
from report import *
from frames import sources
from decimal import Decimal
def files(d):
    manifest=read(F/(d+'.json'))
    checks=[]
    for s,f in sources(d):
        with f.open('rb')as stream:match=hashlib.file_digest(stream,'sha256').hexdigest()==manifest['inputs'][s]
        assert match
        comp=None
        if s=='archived':
            comp=read(f.parent.parent/'run.json')['parts']=={t['part']:t['sha256']for t in manifest['parts']}
            assert comp
        checks.append(dict(day=d,source=s,paperHash=manifest['inputs'][s],paperChecked=match,tapeVsArchive=comp))
    return checks
def readcsv(k):
    with (OUT/(k+'.csv')).open(encoding='utf-8-sig')as fd:return list(csv.DictReader(fd))
def validate(name):
    data={(x['source'],x['stress'],x['policy'],x['day']):x for x in readcsv(name+'_daily') if x['valid']=='True'}
    done=0
    for row in readcsv(name+'_comparison'):
        sample=row['sample'];base=row['base'];var=row['variant']
        selected=[]
        for (src,st,tag,d),v in data.items():
            if (src,st,tag)!=(row['source'],row['stress'],var):continue
            ref=data.get((src,st,base,d))
            if not ref or (sample=='unbroken'and d not in whole)or (sample=='december'and d<'2026-12-01')or (sample=='omit_two'and d in ('2026-11-17','2026-12-08')):continue
            selected.append((ref,v))
        profit=lambda x:Decimal(x['profit'])
        assert int(row['days'])==len(selected)
        deltas=[profit(v)-profit(z) for z,v in selected]
        assert Decimal(row['delta'])==sum(deltas) and Decimal(row['exBest'])==sum(deltas)-max(deltas)
        for field,formula in [('net',profit),('trades',lambda x:int(x['trades'])),('losses',lambda x:int(x['losses'])),('red',lambda x:profit(x)<0)]:
            assert Decimal(row[field])==sum(formula(v)for _,v in selected)
        done+=1
    return done
def summary():
    checks=[];tapes=[];stat=Counter()
    for d,inv in sorted(read(B/'inventory.json').items()):
        if not inv['eligible']:continue
        rec=read(F/(d+'.json'));checks.extend(files(d));tapes.extend(dict(day=d,**p) for p in rec['parts'])
        assert sum(p['packets']for p in rec['parts'])==rec['packets']
        assert inv['parts']==[p['part'] for p in rec['parts']]
        for n in ['orders','packets','backwards','afterTape']:stat[n]+=rec[n]
    table('hash_checks',checks);table('tape_parts',tapes)
    print('manifests',len(checks),'parts',len(tapes),stat)
    for tag in ('alternative','exploratory','shadow'):
        print(tag,validate(tag))
    ds=defaultdict(dict)
    for x in readcsv('tape_quality'):
        ds[x['day']].update({k:x[k] for k in ('day','packets','badParts','largestGap','knownDefect','whole')})
    paths=[]
    for tag,q in [('alternative',['pair','four_rest','floor_all','orb_not_stretched']),('exploratory',['stall','fade','ts_c20_9y_align']),('shadow',['orb_no_range','orb_no_range_exhaustion','warm_leader'])]:
        for x in readcsv(tag+'_daily'):
            if x['stress']!='0'or x['valid']!='True' or x['policy']not in q:continue
            pre=x['source']+'_'+x['policy']
            ds[x['day']].update({pre+'_'+k:x[k]for k in ('profit','trades','losses')})
        for x in readcsv(tag+('_events'if tag=='exploratory'else '_decisions')):
            if x['policy']not in q or not x.get('net'):continue
            paths.append(dict(source=x['source'],day=x['day'],policy=x['policy'],book=x['book'],key=x['key'],
                  trigger=ist(float(x['trigger'])),buyTime=ist(float(x['entry'])),sellTime=ist(float(x['tOut'])),
                  state=x.get('state',x.get('regime')),decision=x['decision'],buy=x['buy'],sell=x['sell'],units=x['units'],net=x['net'],
                  basis=x['basis'],askMismatch=abs(float(x.get('askError')or 0))>.011,bidMismatch=abs(float(x.get('bidError')or 0))>.011))
    table('matched_days',ds.values());table('key_orders',paths)
    print('days',len(ds),'orders',len(paths),'pair differences',sum(r['policy']=='pair' and (r['askMismatch']or r['bidMismatch'])for r in paths))
if __name__=='__main__':
    psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    whole={r['day']for r in readcsv('tape_quality')if r['whole']=='True'}
    summary()
