"""Generated observer comparisons against Doc 239. Private files, no market inputs."""
import argparse
import json
import subprocess
import tempfile
import threading
import time
from pathlib import Path
from contextlib import contextmanager

from observer239 import ROOT, Recorder, progress, make_script, matched, stats
from apex import host_perf as hp

CASES={'flat':(8,False,False),'depth':(8,True,False),'held':(8,True,True),
       'ten':(10,True,True),'wide':(150,True,True)}
FIELDS=('inputs','accounts','snapshots','normalizedFiles','publications','checkpoints','gaps')


@contextmanager
def counters(rows,trace):
    """Off the callbacks. One interval per worker or pair. Trace adds a 1 Hz sample."""
    stop=threading.Event()
    with hp._counters(stop) as read:
        def sample():
            row=read()
            rows.append(dict(wall_ms=time.time_ns()//1000000,ac=hp._power(),**row))
        def collect():
            while not stop.wait(1):
                sample()
        if trace:
            thread=threading.Thread(target=collect)
            thread.start()
        try:
            yield
        finally:
            if trace:
                stop.set()
                thread.join()
                stop.clear()
            sample()


def run(args,folder):
    node,why=Recorder.runtime()
    assert node,why
    cmd=Recorder.command(node)
    flags=cmd[1:cmd.index(str(Recorder.SCRIPT))]
    archive=json.loads((ROOT/'docs/evidence239/burst1.json').read_bytes())
    before={t['case']:t for t in archive['trials'] if t['variant']=='after'}
    order=['before','after','after','before'] if not args.reverse else ['after','before','before','after']
    result=dict(generated_only=True,matched=args.matched,trace=args.trace,trials=[],intervals=[])
    total=len(args.cases)*4
    for case in args.cases:
        width,later,held=CASES[case]
        script=folder/(case+'.cjs')
        make_script(script,args.trace,held)
        if args.trace:
            s=script.read_text(encoding='utf8')
            for a,b in [('const all=[],times=[]','const wall=[],all=[],times=[]'),
                        ('times.push(elapsed);','wall.push(Math.round(performance.timeOrigin+performance.now()));times.push(elapsed);'),
                        ('const out={tradeCheck,','const out={wall,tradeCheck,')]:
                assert s.count(a)==1
                s=s.replace(a,b)
            script.write_text(s,encoding='utf8')
        def command(v):
            return [node,*flags,str(script),str(width),v,str(ROOT if v=='after' else args.original.resolve()),
                    '--inspect236','--samples',*(['--later'] if later else []),*(['--trace'] if args.trace else [])]
        n=2 if args.matched else 1
        for i in range(0,len(order),n):
            labels=order[i:i+n]
            progress(len(result['trials']),total,f'{case} · {width} rows · {" / ".join(labels)}')
            batch=dict(case=case,labels=labels,samples=[])
            with counters(batch['samples'],args.trace):
                if args.matched:
                    trials=list(matched([command(v) for v in labels]))
                else:
                    trials=[json.loads(subprocess.check_output(command(labels[0]),cwd=ROOT))]
            result['intervals'].append(batch)
            for v,t in zip(labels,trials,strict=True):
                assert t['variant']==v and len(t['times'])==721 and bool(t['tradeCheck'])==held
                assert t['tradeCheck']==before[case]['tradeCheck']
                if v=='before':
                    assert t['sourceHash']==before[case]['sourceHash']
                    assert t['proof']==before[case]['proof']
                for key in FIELDS:
                    assert t['proof'][key]==before[case]['proof'][key],key
                t['case']=case
                if held:
                    t['hold']=stats(t['times'][:696])
                    t['firstFlat']=t['times'][696]
                result['trials'].append(t)
                print(case,v,t.get('hold',t['timed']),flush=True)
            args.output.write_text(json.dumps(result,separators=(',',':'))+'\n',encoding='utf8')
    progress(total,total,'All inputs, account clocks, checkpoints and journals verified')


if __name__=='__main__':
    if not __debug__:raise SystemExit('Assertions required')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('original',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('cases',nargs='+',choices=list(CASES))
    for k in ('trace','matched','reverse'):
        p.add_argument('--'+k,action='store_true')
    with tempfile.TemporaryDirectory(prefix='generated240-') as d:
        run(p.parse_args(),Path(d))
