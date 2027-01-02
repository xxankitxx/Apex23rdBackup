"""Read generated timing receipts only. Preserve every tail, including host stalls."""
import json
import statistics as st
from collections import defaultdict
from reconstruct266 import DOCS, names, read_pairs, report, summary, SIDES, rank

HERE = DOCS / 'evidence268'


def read(folder, name):
    return json.loads((folder / (name + '.json')).read_bytes())


def stats(times):
    times = sorted(times)
    return dict(n=len(times), p99=times[rank(len(times))-1], peak=max(times),
                over100=sum(t > 100 for t in times))


def sensitivity(folder):
    rows = list(read_pairs(folder))
    jobs = defaultdict(list)
    for r in rows:
        jobs[r['name'], r['trial']].append(r)
    assert len(jobs) == 38
    out = []
    for (name, trial), pair in jobs.items():
        result = [stats(r[s]['elapsed'] for r in pair) for s in SIDES]
        delta = round(result[1]['p99'] - result[0]['p99'], 4)
        out.append(dict(name=name, trial=trial, spec=pair[0]['spec'], before=result[0],
                        after=result[1], delta=delta))
    # Sensitivity check only. No dropped group changes the headline.
    omit = {}
    for name in names:
        keep = [r for r in rows if r['name'] != name]
        omit[name] = summary(keep, 36.5043)
    clocks = {}
    for name in names:
        obs = read(folder, 'host-'+name)['rows']
        mhz = [r['actual_mhz'] for r in obs if r['actual_mhz'] is not None]
        clocks[name] = dict(n=len(mhz), median=st.median(mhz) if mhz else None)
    return dict(faster=sum(r['delta']<0 for r in out), slower=sum(r['delta']>0 for r in out),
                trials=out, omitOneGroup=omit, cohortMHz=clocks)


def identical():
    group = read(HERE, 'same')
    assert group['same'] and not group['packed'] and not group['load']
    assert read(HERE, 'host-same')['status'] == 0
    assert [r['spec'] for r in group['runs']] == ['150@1r','150@1@1r']
    original = read(DOCS/'evidence267','concurrent')['runs'][0]
    rows = []
    for run in group['runs']:
        assert run['methods'] == [original['methods'][1]]*2
        assert run['hash'] == original['hash']
        assert len(run['rows']) == run['accepted'] == 232
        for i,x in enumerate(run['rows']):
            assert x['i'] == i and x['first'] == SIDES[(i&1)^run['reverse']]
            assert x['before']['io']['bytes'] == x['after']['io']['bytes']
            if i>=10:
                rows.append(x)
    assert len(rows)==444
    return dict(fixedCutoff=36.5043,**summary(rows,36.5043))


def verify(save=False):
    new = report(HERE)
    old = report(DOCS/'evidence267')
    assert old == read(DOCS/'evidence267','new-p99')
    assert old['all']['before']==36.5043 and old['all']['after']==37.0969
    tr = read(HERE, 'tails')
    for field in SIDES:
        assert new['all'][field]==tr['current']['buckets']['all'][field]['p99']
    values = {'new-p99':new, 'sensitivity':dict(identical=identical(),
        old=sensitivity(DOCS/'evidence267'),current=sensitivity(HERE))}
    for name, data in values.items():
        if save:
            (HERE/(name+'.json')).write_bytes((json.dumps(data,indent=1)+'\n').encode())
        else:
            assert read(HERE,name)==data
    print('Reconstructed Doc 267 and Doc 268 plus identical-code pair',new['all'])
