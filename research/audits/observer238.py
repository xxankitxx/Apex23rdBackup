"""Generated-only Doc 238 measurements. No market data. Compare the exact Doc 237 worker."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

from observer237 import ROOT, TRACE, Recorder, progress, stats, detailed
from observer236 import matched


def phases(script):
    detailed(script)
    text = script.read_text(encoding='utf8')
    def change(a, b):
        nonlocal text
        assert text.count(a) == 1, a
        text = text.replace(a, b)
    change('720,724,1028','720,724,756,760,768,828,832,836,844,848,1028')
    # Keep the fixed-work check AND the native thread time. Windows thread
    # counters are coarse, so expose both and make no per-phase CPU claim.
    change('const started=process.hrtime.bigint();', 'const cpu=process.threadCpuUsage();const started=process.hrtime.bigint();')
    change('const elapsed=Number(process.hrtime.bigint()-started)/1e6;', '''
      const elapsed=Number(process.hrtime.bigint()-started)/1e6;
      const delta=process.threadCpuUsage(cpu);
    ''')
    change('controlUs:round(reference())','threadMs:round((delta.user+delta.system)/1000),controlUs:round(reference())')
    change('out.slowest=all.sort','out.records=all.slice();out.slowest=all.sort')
    script.write_text(text,encoding='utf8')


def run(args, folder):
    node,reason=Recorder.runtime()
    assert node,reason
    cmd=Recorder.command(node)
    flags=cmd[1:cmd.index(str(Recorder.SCRIPT))]
    archive=json.loads((ROOT/'docs/evidence237/standard1.json').read_bytes())
    script=TRACE
    if args.trace:
        script=folder/'profile.cjs'
        phases(script)
    order=['before','after','after','before']
    if args.reverse:
        order=['after' if k=='before' else 'before' for k in order]
    if args.original_only:
        order=['before']*2
    cases={'all':[(150,False),(10,False),(8,False),(8,True)], '150':[(150,False)],'8':[(8,False)],'10':[(10,False)]}[args.case]
    # Preserve the cold and slowest subsequent handler reports that were
    # previously discarded. No modification inside the measured callbacks.
    if not args.trace:
        script=folder/'summary.cjs'
        text=TRACE.read_text(encoding='utf8')
        for rel in ('./observer_compare234.cjs','../../tests/observer187.cjs'):
            text=text.replace("require('"+rel+"')","require("+json.dumps(str((TRACE.parent/rel).resolve()))+")")
        text=text.replace("path.resolve(__dirname,'../..')",json.dumps(str(ROOT)))
        text=text.replace('const out={variant,','const out={summary:observer.err.find(s=>s.includes("work over")),variant,')
        script.write_text(text,encoding='utf8')
    result=dict(generated_only=True,matched=args.matched,trials=[],summaries=[])
    for width,later in cases:
        ref=next((t for t in archive['trials'] if t['variant']=='after' and t['width']==width and
                 (t['testDay']=='2026-12-29')==later),None)
        baseline_hash=next(t['sourceHash'] for t in archive['trials'] if t['variant']=='after')
        groups={}
        def command(label):
            return [node,*flags,str(script),str(width),label,
                    str(ROOT if label=='after' else args.original.resolve()),'--inspect236','--samples',
                    *(['--later'] if later else []),*(['--trace'] if args.trace else [])]
        for i,label in enumerate(order):
            progress(len(result['trials']),len(order)*len(cases),
                     f"{width} options, {label}"+(" with depth" if later else ""))
            if args.matched:
                if i%2==0:
                    pair=matched([command(k) for k in order[i:i+2]])
                t=next(pair)
            else:
                t=json.loads(subprocess.check_output(command(label),cwd=ROOT))
            assert t['variant']==label and len(t['times'])==721
            if label=='before':
                assert t['sourceHash']==baseline_hash
                if ref is None:
                    assert width==10
                    ref=t
                assert t['proof']==ref['proof']
            groups.setdefault(label,[]).extend(t['times'])
            result['trials'].append(t)
            print(width,label,t['timed'],flush=True)
        for sample in result['trials'][-len(order):]:
            for field in ('inputs','accounts','snapshots','normalizedFiles','publications','checkpoints','gaps'):
                assert sample['proof'][field]==ref['proof'][field],field
        result['summaries'].append(dict(width=width,later=later,**{k:stats(v) for k,v in groups.items()}))
    args.output.write_text(json.dumps(result,separators=(',',':'))+'\n',encoding='utf8')
    progress(len(result['trials']),len(result['trials']),'Checked account, snapshot and journal digests')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('original',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--case',choices=('8','10','150','all'),default='all')
    for k in ('trace','matched','reverse','original-only'):
        p.add_argument('--'+k,action='store_true')
    with tempfile.TemporaryDirectory(prefix='generated238-') as td:
        run(p.parse_args(),Path(td))
