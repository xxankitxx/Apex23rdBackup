"""Generate a full register of Doc 269 groups from generated timings only."""
import argparse
import statistics
from collections import defaultdict
from verify269 import OUT, SIDES, load, stats
from attribution269 import phase

HEADER = ['Workload', 'N per arm', 'P50', 'P95', 'P99', 'Maximum', '>100 ms', 'Faster', 'Median Δ']
RULE = ['---'] + ['---:']*(len(HEADER)-1)

def line(seq):
    return '| '+' | '.join(map(str,seq))+' |'

def paired(name, rows):
    pairs=list(rows)
    a,b=zip(*pairs)
    before,after=stats(a),stats(b)
    delta=[y-x for x,y in pairs]
    columns=[f'{before[k]:.3f} → {after[k]:.3f}' for k in ('p50','p95','p99','max')]
    return line([name,len(a),*columns, f"{before['over100']} → {after['over100']}",sum(t<0 for t in delta),f'{statistics.median(delta):+.4f}'])

def pairs(run):
    if 'rows' in run:
        for pair in run['rows'][10*run['hz']:]:
            yield pair['before'],pair['after']
    else:
        for i,item in enumerate(zip(*(run[s]['rows'] for s in SIDES),strict=True)):
            if i>=10*run['hz']:
                yield item

def measure(runs, kind):
    blocks=defaultdict(list)
    for r in runs:
        hz=r['hz']
        for x,y in pairs(r):
            i=x['i'] if 'i' in x else None
            if i is None:raise ValueError('missing index')
            assert y['i']==i and bool(x.get('io'))==bool(y.get('io'))
            for k in ('all', phase(i,hz),'writing' if x.get('io') else 'noWrite',
                      'terminal' if i==232*hz-1 else 'other'):
                blocks[k].append((x[kind],y[kind]))
    return blocks

def pair_table(label,blocks):
    rows=[line(HEADER),line(RULE)]
    for name,values in blocks.items():
        rows.append(paired(name,values))
    return ['## '+label,'',*rows,'']

def trial_tables(title,names,summary,shared):
    rows={}
    grouped={}
    details={}
    for name in names:
        data=load(name)
        by_rate=defaultdict(list)
        for index,r in enumerate(data['runs'],1):
            values=list(pairs(r))
            ident=f"{name} / {index} / {r['spec']}"
            rows[ident]=[(x['elapsed'],y['elapsed']) for x,y in values]
            by_rate[r['hz']].extend(rows[ident])
            if shared:
                for i,row in enumerate(r['rows']):
                    for side in SIDES: row[side]['i']=i
            for side,vals in zip(SIDES,zip(*rows[ident])):
                check=summary['pressure']['trials'][f"{name}-{index}-{r['spec']}"] if shared else summary['isolated'][name]['run'+str(index)+'-'+r['spec']]
                assert stats(vals)['p99']==check[side]['p99']
        for hz,values in by_rate.items():grouped[f'{name} / {hz} Hz']=values
        for k,v in measure(data['runs'],'elapsed').items():
            if k not in ('other','all'):details[name+' / '+k]=v
    return [*pair_table(title+' by frequency',grouped), *pair_table(title+' by input and order',rows),
            *pair_table(title+' by phase',details)]

def saves():
    before_after={}
    for name in ('alt5','alt5Reverse','alt4','alt4Reverse','alt2','alt2Reverse',
                 'image5','image5Reverse','image4','image4Reverse','image2','image2Reverse'):
        writes=[(a,b) for r in load(name)['runs'] for a,b in pairs(r) if a['io']]
        for stage in ('elapsed','calc','scores','books','snapshot','serialize','write','swap'):
            before_after[name+' / '+stage]=[(a[stage],b[stage]) for a,b in writes]
        for stage in ('open','data','close'):
            before_after[name+' / file '+stage]=[(a['io'][stage],b['io'][stage]) for a,b in writes]
    return pair_table('Alternating workers on matched writes only',before_after)

def report():
    d=load('summary')
    out=['# Doc 269 · All trials and phase timings','',
         'Generated inputs only. The left value is the immediate control and the right value is the revised worker. Times are milliseconds. Faster counts strictly shorter revised times. The median difference uses each matched pair, revised minus control. N is a number of input pairs, never independent trading days. Nearest ranks are pooled within each row. With fewer than 100 samples the P99 equals the maximum.','',
         'A spec lists the option count, logical Hz and optional order bit separated by @. A trailing r means a richer fixture. The first ten logical seconds are excluded on both sides. Buy and sale are the transition inputs. Held excludes the buy. Post includes the last callback. The terminal and write rows overlap these phases. Nested file and calculation clocks overlap their parents. Never add rows together.','',
         'The sameIndependent, alt2Control and image5Control rows use identical source on both sides. Order is alternated by input in alt and image groups except imageSeq. In sequential runs the first process completes its trial before the second begins. The 1 and 2 Hz groups are separated here even when the fixture contains both. By-phase and pooled pressure rows intentionally include the complete named workload. See Doc 269 for clock boundaries and conditions.','']
    out.extend(trial_tables('Independent workers',list(d['isolated']),d,False))
    shared=[k[4:] for k in d['pressure']['groups'] if k.startswith('job-')]
    out.extend(trial_tables('Shared heap',shared,d,True))
    out.extend(saves())
    out.extend(['## Paced events, including startup','',
                'Handler and end-to-end observations below concern separate executions. The WAIT and DONE columns are P99 time to handler and P99 time to return respectively. They include the different origins documented in Doc 269. Entry is included in this table’s held group.','',
                line(['Stream','Phase','N per arm','Handler P50','Handler P99','WAIT','DONE','DONE peak','DONE >100 ms']),line(RULE)])
    for key in ('cpu','stage','windows','repeat','clock','clock2'):
        for label in ('all','afterFirst','first','second','entry','held','sale','post','close','writing'):
            a,b=[d[key][s][label] for s in SIDES]
            assert a['done']['n']==b['done']['n']
            def compare(metric,q):
                return ' → '.join(f'{x[metric][q]:.3f}' for x in (a,b))
            out.append(line([key,label,a['done']['n'],compare('work','p50'),compare('work','p99'),compare('wait','p99'),
                             compare('done','p99'),compare('done','max'),f"{a['done']['over100']} → {b['done']['over100']}"]))
    return '\n'.join(out)+'\n'

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--save',action='store_true')
    args=p.parse_args()
    if not __debug__:raise SystemExit('Checks need assertions.')
    result=report()
    dest=OUT/'register.md'
    if args.save:
        dest.write_bytes(result.encode('utf8'))
    else:
        assert dest.read_text(encoding='utf8')==result
    print('Register matched',sum(s.startswith('| ') for s in result.splitlines())-16,'data rows in eight tables.')
