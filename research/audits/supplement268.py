"""Recheck launch and independent-worker controls using generated measurements only."""
import hashlib
import json
from pathlib import Path

from check260 import stats
from interleave268 import verify as verify_alternate
from arrival268 import calculate

ROOT=Path(__file__).resolve().parents[2]
FROZEN=ROOT/'docs/evidence267'
def previous(key):
    return json.loads((FROZEN/(key+'.json')).read_bytes())


def method(root, *, legacy=False):
    """Current identity by default. Only pre-273 receipts omit the worker."""
    def stamp(names, prefix='', seed='', worker=False):
        text=seed
        for key in names.split():
            raw=(root/'apex/static'/(prefix+key+'.js')).read_bytes()
            text+=key+'\0'+raw.decode('utf8').replace('\r\n','\n')+'\0'
        if worker:
            raw=(root/'apex/session_evidence.cjs').read_bytes()
            text+='session_evidence.cjs\0'+raw.decode('utf8').replace('\r\n','\n')+'\0'
        return hashlib.sha256(text.encode()).hexdigest()
    score=stamp('levels stocks flows model research','insight-')
    studies=stamp('entry253 exit253 studies253',seed=score[:24])
    return stamp('accounts254 learning254 sr-paper sr-level-books premium-lab discovery234 forward234 execution234',
                 seed=studies[:24],worker=not legacy)


def observations(run):
    assert run['held']==90 and run['ledger']==29
    assert run['accepted'] in (232,464,928,1160)
    assert run['changes']==(232 if run['accepted']==232 else 233)


def runtime_only(load):
    """Same worker and runtime settings, with or without the optional image."""
    import re
    import statistics
    sample = load('loader')
    assert sample['bootstrapChecks'] == 2
    assert sample['platform'] == 'win32' and sample['heapLimit'] > 0
    assert sample['builtins'] == ['fs','path','url','net','crypto']
    assert sample['flags'] == ['--no-lazy','--max-old-space-size=96','--max-semi-space-size=16']
    assert 0 < sample['imageBytes'] <= 32 * 1024 * 1024 and sample['imageMs'] > 0
    assert len(sample['digests']) >= 10 and 'current.json' in sample['digests']
    assert all(re.fullmatch('[0-9a-f]{64}', x) for x in sample['digests'].values())
    assert sample['pairs'] == 24 and len(sample['rows']) == 48
    arms = ['baseline', 'image']
    assert all(sample['prep'][k]['files'] >= 16 for k in arms)
    for i, row in enumerate(sample['rows']):
        n = i // 2
        assert row['n'] == n and row['build'] == arms[(i+n+1) % 2]
        assert 0 < row['start'] <= row['preload'] <= row['listener'] <= row['state']
        assert row['state'] < row['placed'] <= row['returned'] <= row['elapsed']
        assert row['maxRSS'] > 0
    groups = [[r for r in sample['rows'] if r['build'] == arm] for arm in arms]
    def summary(key):
        a,b = [[r[key] for r in group] for group in groups]
        def describe(x):
            r = stats(x)
            if key == 'maxRSS':
                return {k:v for k,v in r.items() if not k.startswith('over')}
            return r
        return {'baseline':describe(a), 'image':describe(b),
                'lower':sum(x > y for x,y in zip(a,b)),
                'medianDifference':statistics.median(y-x for x,y in zip(a,b))}
    return {k:summary(k) for k in ('placed','returned','maxRSS')}


def equivalence(load):
    raw, repeat = load('verifiedJS'), load('rerunJS')
    def result(name):
        assert raw[name] == repeat[name] and raw[name]['exit'] == 0
        return json.loads(raw[name]['result'])
    wire = result('wire268')
    assert wire['checks'] == 244 and wire['measured'] == 162
    assert wire['keys'] == [90578,29125]
    books = result('books268')
    assert books['steps'] == 848 and books['buys'] == books['sales'] == 240
    assert [books[k]['pairs'] for k in ('before','after')] == [21960,17310]
    for field in ('quotes','sweeps','affordable','fees'):
        assert books['before'][field] == books['after'][field] > 0
    stocks = result('stocks268')
    assert [s['observer'] for s in stocks] == [False,True]
    for s in stocks:
        for phase in ('held','sold'):
            assert s[phase] == 40
            assert [s[k][phase]['symbols'] for k in ('before','after')] == [4000,2000]
    research = result('research268')
    assert research['cases'] == 5324 and research['invalid'] == 8
    assert research['after'] == 336617 and research['frozen'] == 425038
    flow = result('flow268')
    assert flow['views'] == 3597 and flow['frozen']
    assert [flow[k]['futureFormats'] for k in ('before','after')] == [2044,236]
    pilots = load('pilots')
    assert pilots['earlyChannel']['exit'] != 0 and "'image': False" in pilots['earlyChannel']['output']
    assert pilots['earlyChannel2']['exit'] == 0 and "'image': True" in pilots['earlyChannel2']['output']


def clocks(load):
    """Do not subtract Date.now values from different processes to time transport."""
    arms = {a:[] for a in ('before','after')}
    invalid = []
    calls = json.loads(load('independent')['journals']['output'].splitlines()[-1])['calls']
    for key in ('','-reverse'):
        original, extra = load('pipe'+key), load('clock'+key)
        assert len(original)==len(extra)==2
        for base, repeat in zip(original,extra):
            name = base['build']
            for k in ('build','sent','accepted','fills','streams','journalRows'):
                assert repeat[k] == base[k], (key,name,k)
            invalid.append(sum(row['lag']<row['publisher'] for row in base['trace']))
            health = repeat['health']
            assert health['sequence']==422 and all(health[k]==0 for k in (
                'gaps','skipped','failures','ageRejected','inputRejected','reordered',
                'detailFailures','snapshotFailures','restoreFailures','seqResets'))
            assert len(repeat['trace'])==211
            assert sum(r['appends'] for r in repeat['trace'])==calls
            ready = end = 0
            for i, r in enumerate(repeat['trace']):
                assert r['seq']==2*i+2 and r['image']==(name=='after')
                s, b, e, w = (int(r[k+'Ns']) for k in ('sent','received','end','ready'))
                assert ready<=s<=b<=e and end<=b and s<=w
                assert r['inboundMs']==(b-s)/1e6 and r['completeMs']==(e-s)/1e6
                assert r['producerWaitMs']==(w-s)/1e6
                ready, end = w,e
                arms[name].append(r)
    out = {'negativeWallSamples':invalid}
    for a,rows in arms.items():
        assert len(rows)==422
        out[a]={k:stats(r[k] for r in rows) for k in ('inboundMs','completeMs','producerWaitMs','ms')}
        out[a]['heldCompletion'] = stats(r['completeMs'] for r in rows if 148<=r['seq']<330)
        out[a]['entryCompletion'] = stats(r['completeMs'] for r in rows if r['seq']==148)
        out[a]['saleCompletion'] = stats(r['completeMs'] for r in rows if r['seq']==330)
        out[a]['wallEarlier'] = sum(r['lag']<r['publisher'] for r in rows)
    return out


def verify(load,host):
    equivalence(load)
    extra=load('additional')
    timings=load('timing')
    items={i['name']:i for i in extra}
    assert len(extra)==len(items)==11
    for k in items:
        assert timings[k]['status']=='done'
    methods=load('concurrent')['runs'][0]['methods']
    assert methods[1]==method(ROOT,legacy=True)
    for name in ['concurrent','swap','sustained','normal','opposite','exit8','loadA','loadB','rich','packed','packedflat','same']:
        for run in load(name)['runs']:
            observations(run)

    def sequential(name,key):
        s=host(name)
        trials=load(name)
        assert [r['spec'] for r in trials['runs']]==[a for a in items[name]['command'] if '@' in a]
        assert trials['flags']==load('isoQuiet')['flags']
        groups={a:[] for a in ('before','after')}
        for r in trials['runs']:
            assert r['hz']==int(key[-1]) and r['width']==150
            hz=r['hz']
            left,right=(r[k]['rows'] for k in groups)
            if r['reverse']:
                left,right=right,left
            assert left[-1]['at']+left[-1]['elapsed'] < right[0]['at']
            assert [(x['io'] or {}).get('bytes') for x in left]==[(x['io'] or {}).get('bytes') for x in right]
            for i,arm in enumerate(groups):
                a=r[arm]
                assert a['methods']==[methods[i]]
                assert a['spec']==r['spec'] and a['build']==arm
                assert len(a['rows'])==a['accepted']==232*hz
                assert all(x['i']==j and x['elapsed']>0 and x['gc']>=0 and
                           s[0]['start']<=x['at']<x['at']+x['pre']/1000+x['elapsed']<=s[-1]['end']
                           for j,x in enumerate(a['rows']))
                groups[arm].extend(a['rows'][10*hz:])
        return {k:stats(x['elapsed'] for x in groups[k]) for k in groups}

    def alternate(group):
        rename={'alt'+hz:group+hz for hz in '245'}
        def receipt(k):
            if k=='workloads':
                return [dict(i,name='alt'+i['name'][-1]) for i in extra if i['name'] in rename.values()]+[
                    i for i in load('workloads') if i['name']=='sameIndependent']
            return load(rename.get(k,k))
        return verify_alternate(receipt,lambda k:host(rename.get(k,k)),
                                same_candidate=group=='imageOnly')

    for name in ('isoRich','isoQuiet','isoFlat','isoRepeat','isoRepeatFlat','alt2','alt4','alt5','sameIndependent',
                 *(k for k in items if k.startswith('image'))):
        ref=name if not name.startswith('image') else 'alt'+name[-1]
        saved=previous(ref)['runs']
        for r in load(name)['runs']:
            compare=next(t for t in saved if t['spec']==r['spec'])
            for arm in ('before','after'):
                a=r[arm]
                observations(a)
                assert a.get('image',False)==(name.startswith('image') and arm=='after')
                for field in ('ledger','accepted','changes','held','hash','snapshotHash'):
                    assert a[field]==compare[arm][field],(name,r['spec'],arm,field)
    result={'runtimeOnly':runtime_only(load),'transport':clocks(load)}
    for key in ('arrivalBusy','arrivalQuiet','arrivalRecheck'):
        d=load(key)
        assert len(d['rows'])==48 and calculate(d['rows'])==d['summary']
        result[key]=d['summary']
    for pre, name in [('final','arrivalBusy'), ('post','arrivalRecheck')]:
        for lang in ('JS','Python'):
            first, last = timings[pre+lang], timings[name]
            assert first['started'] < last['started'] < last['ended'] < first['ended']
            assert timings['arrivalQuiet']['started'] > first['ended']
    supplementary = load('followup')
    assert [(r['monitor'],r['receipt']) for r in supplementary] == [
        ('arrivalRecheck','arrivalRecheck'),('loaderControl','loader'),
        ('clockAB','clock'),('clockBA','clock-reverse')]
    for r in supplementary:
        record = timings[r['monitor']]
        assert record['status']=='done' and record['started']<record['ended']
        assert r['command'] == load('verifiedCommands')[r['monitor']].split()
    assert timings['clockAB']['ended'] < timings['clockBA']['started']
    assert load('arrivalRecheck')['rows'][0]['output']==load('arrivalQuiet')['rows'][0]['output']
    result['imageSeq']={hz:sequential('imageSeq'+hz,'alt'+hz) for hz in '245'}
    for prefix in ('image','imageOnly'):
        result[prefix]=alternate(prefix)
    return result
