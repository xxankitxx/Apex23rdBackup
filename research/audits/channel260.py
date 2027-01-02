"""Doc 260. Fresh Windows recorder and Node worker, 49 generated states at 4 Hz.

Use the frozen pre-edit Python and JS control for the before arm. The observer
hook captures its existing phase markers in memory and writes only at EOF.
Windows CPython perf_counter and Node hrtime use the host performance counter.
"""
import argparse
import tempfile
import os
import json
import math
from pathlib import Path
import re
import time
from unittest.mock import patch

import channel259 as previous
from channel259 import harness


# Only the test child compiles the extra assignment. It exposes the worker's
# completed timing array, never the line or its payload. Snapshot and learning
# timings are subdivisions. Unreached stages remain null, never zero-filled.
HOOK = r"""
const now=()=>Number(process.hrtime.bigint())/1e6;
const startup={preload:now()}, samples=[], starts=[], trace=[];
const runtime={eager:process.execArgv.includes('--no-lazy'),cache:!!process.env.NODE_COMPILE_CACHE};
const lines=require('node:readline'), fs=require('node:fs'), path=require('node:path');
const proto=require('node:module').prototype, compile=proto._compile;
proto._compile=function(source,filename,...rest){
  if(filename===process.argv[1]){
    startup.compile=now();
    proto._compile=compile;
    const key='account(tm,line);';
    if(source.split(key).length!==2)throw Error('Missing unique worker timing boundary');
    source=source.replace(key,key+'globalThis.__timing260=tm;');
  }
  return compile.call(this,source,filename,...rest);
};
function details([seq,at,end,tm]){
  const delta=(a,b)=>a>0 && b>0 ? +(b-a).toFixed(4) : null;
  const phases={};
  ['parse','files','calc','sample','row','snapshot'].forEach((key,i)=>{
    phases[key]=delta(tm[i],tm[i+1]);
  });
  return {seq,at,end,phases,
    scores:delta(tm.scoreStart,tm.scoreEnd),books:delta(tm.scoreEnd,tm.booksEnd),
    learn:delta(tm.learnStart,tm.learnEnd),record:delta(tm.booksEnd,tm.recordEnd),
    pack:delta(tm[7],tm.packEnd),serialize:delta(tm.packEnd,tm[8]),
    write:delta(tm[8],tm[9]),swap:delta(tm[9],tm[10])};
}
const create=lines.createInterface;
lines.createInterface=function(...args){
  const input=create.apply(this,args), emit=input.emit;
  startup.reader=now();
  input.emit=function(name,...values){
    if(name==='line')startup.firstLine??=now();
    const seq=name==='line' && Number(values[0].split('\t',1)[0]);
    if(!seq)return emit.call(this,name,...values);
    globalThis.__timing260=null;
    const wall=Date.now(), at=now();
    const result=emit.call(this,name,...values);
    const end=now();
    trace.push([seq,at,end,globalThis.__timing260]);
    samples.push([seq,end-at]);
    starts.push([seq,at-trace[0][1],wall]);
    return result;
  };
  input.on('close',()=>{
    fs.writeFileSync(path.join(__dirname,'timing.json'),JSON.stringify(samples));
    fs.writeFileSync(path.join(__dirname,'starts.json'),JSON.stringify(starts));
    fs.writeFileSync(path.join(__dirname,'trace260.json'),JSON.stringify({startup,runtime,trace:trace.map(details)}));
  });
  return input;
};
"""


def now():
    return time.perf_counter_ns() / 1e6


def trial(root, cache, prepared=False):
    stamps, commits, sends = {}, [], []
    measured = harness.paced236.measured
    preparation = {}

    class Writer(harness.LiveStateBlob):
        def __init__(self, **kwargs):
            super().__init__(**kwargs)
            signal = self._signal

            def stamp(handle):
                commits.append(now())  # seqlock complete, just before the native wake
                return signal(handle)

            self._signal = stamp

    class Recorder(harness.read_recorder(root)):
        @classmethod
        def _compile_directory(cls):
            return cache

        @classmethod
        def _windows_pipe(cls):
            pair = super()._windows_pipe()
            stamps['pipe'] = now()
            return pair

        @classmethod
        def _launch(cls, *args, **kwargs):
            if prepared:
                from apex.observer_prepare import prepare, location
                command, = args
                env=kwargs['env']
                folder=location(cls.SCRIPT,command[0],env)
                if not (folder/'ready').exists():
                    preparation.update(prepare(cls.SCRIPT,command,env))
            stamps['launch'] = now()
            proc = super()._launch(*args, **kwargs)
            stamps['spawned'] = now()
            return proc

        def _send(self, proc, sequence, data, extra):
            sends.append(now())
            return super()._send(proc, sequence, data, extra)

    def collect(directory, folder):
        result = measured(directory, folder)
        stamps['reaped'] = now()
        data = json.loads((directory / 'trace260.json').read_bytes())
        stamps.update(data['startup'])
        launch = stamps['launch']
        for sample, commit, send in zip(data['trace'], commits, sends, strict=True):
            at, end = sample.pop('at'), sample.pop('end')
            assert launch <= commit <= send <= at <= end <= stamps['reaped']
            sample.update(commit=round(commit-launch, 4), send=round(send-launch, 4),
                          start=round(at-launch, 4), end=round(end-launch, 4),
                          commitToStart=round(at-commit, 4), commitToEnd=round(end-commit, 4))
        return dict(**result, preparation=preparation, runtime=data['runtime'], startupMs={k: round(t-launch, 4) for k, t in stamps.items()},
                    traceMs=data['trace'])

    with patch.dict(os.environ, LOCALAPPDATA=str(cache)), \
         patch.object(previous, 'HOOK', HOOK), patch.object(harness, 'LiveStateBlob', Writer), \
         patch.object(harness, 'read_recorder', lambda _: Recorder), \
         patch.object(harness.paced236, 'measured', collect):
        return previous.trial(root, buffered=True)


def check(row):
    previous.check(row)
    s, trace = row['startupMs'], row['traceMs']
    assert row['updatedLaunch'] and s['launch'] == 0 <= s['pipe'] <= s['spawned'] <= trace[0]['commit']
    assert 0 <= s['preload'] <= s['compile'] <= s['reader'] <= s['firstLine'] <= trace[0]['start']
    assert [t['seq'] for t in trace] == previous.SEQUENCES
    for i, t in enumerate(trace):
        assert t['commit'] <= t['send'] <= t['start'] <= t['end'] <= s['reaped']
        assert abs(t['start'] - trace[0]['start'] - row['handlerStartMs'][i]) < .0003
        assert abs(t['end'] - t['start'] - row['handler_ms'][i]) < .0003
        assert abs(t['commitToEnd'] - (t['end'] - t['commit'])) < .0003
        assert abs(t['commitToStart'] - (t['start'] - t['commit'])) < .0003
        phases = t['phases']
        assert all(phases[k] is not None for k in ('parse', 'files', 'calc'))
        assert all(v is None or math.isfinite(v) and v >= 0 for v in phases.values())
        assert sum(v or 0 for v in phases.values()) <= row['handler_ms'][i] + .001
        assert sum(t[k] for k in ('scores', 'books', 'record')) <= phases['calc'] + .01
        if t['learn'] is not None:
            assert 0 <= t['learn'] <= t['books'] + .01
    print('startup ms', s, 'first state', trace[0], 'peak commit to return ms',
          max(t['commitToEnd'] for t in trace), flush=True)


def main():
    if not __debug__:
        raise SystemExit('Run with assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('control', nargs='?', type=Path)
    parser.add_argument('--reverse', action='store_true')
    parser.add_argument('--stem', default='channel', help='Fresh filename stem under docs/evidence260')
    parser.add_argument('--verify', action='store_true', help='Read only, no benchmark')
    parser.add_argument('--prepared',action='store_true')
    args = parser.parse_args()
    if not re.fullmatch('[A-Za-z0-9_-]+', args.stem):
        parser.error('Use only letters, digits, underscores and dashes for --stem')
    root = harness.ROOT
    dest = root / 'docs/evidence260' / (args.stem + ('-reverse' if args.reverse else '') + '.json')
    order = ['after', 'before', 'before', 'after'] if args.reverse else ['before', 'after', 'after', 'before']
    if args.verify:
        if args.control:
            parser.error('Omit the control when verifying')
        rows = json.loads(dest.read_bytes())
        assert [r['build'] for r in rows] == order
        for row in rows:
            assert row['runtime']['eager']==row['runtime']['cache']==bool(args.prepared and row['build']=='after')
            check(row)
        return
    if not args.control:
        parser.error('Provide a scratch control directory')
    control = args.control.resolve()
    script = 'apex/session_evidence.cjs'
    assert (control / script).is_file() and not (control / script).samefile(root / script)
    dest.parent.mkdir(exist_ok=True)
    rows = []
    with dest.open('x', encoding='utf8') as output, tempfile.TemporaryDirectory(prefix='observer260-') as d:
        try:
            for build in order:
                harness.progress(len(rows), 4, '150 options, generated Windows channel, ' + build)
                rows.append(dict(build=build, **trial(control if build == 'before' else root,Path(d)/'cache',args.prepared and build=='after')))
                check(rows[-1])
                assert rows[-1]['runtime']['eager']==rows[-1]['runtime']['cache']==bool(args.prepared and build=='after')
        finally:
            json.dump(rows, output, indent=2, allow_nan=False)
            output.write('\n')
    harness.progress(4, 4, '196 ordered worker publications checked')


if __name__ == '__main__':
    main()
