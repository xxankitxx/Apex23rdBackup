"""Paced channel from Doc 260. Both control and candidate use prepared launchers."""
import argparse
import json
import math
import os
from pathlib import Path
import tempfile
import channel260
from unittest.mock import patch

DEST=Path(__file__).resolve().parents[2]/'docs/evidence269'


def exterior_hook():
    # Keep the original source intact, with no _compile replacement.
    # Observe arrival and completion outside the line event handler.
    src=channel260.HOOK
    start=src.index('const proto=')
    end=src.index('const create=lines.createInterface;',start)
    return src[:start]+"""
const saved=[],move=fs.renameSync;
fs.renameSync=function(...args){
  const result=move.apply(this,args);
  if(path.basename(args[1])==='current.json')saved.push(now());
  return result;
};
function details([seq,at,end]){
  const when=saved.find(z=>z>=at&&z<=end);
  return {seq,at,end,swapOffset:when===undefined?null:+(when-at).toFixed(4)};
}
"""+src[end:]


def flags(hook):
    assert hook.count("const runtime={eager:")==1
    return hook.replace("const runtime={eager:", "const runtime={image:process.execArgv.some(f=>f.startsWith('--snapshot-blob=')),eager:")


def check(r):
    assert r['runtime']==dict(eager=True,cache=True,image=True)
    assert not r['preparation'] and r['preparedBeforeClock']['files']>=16
    assert r['preparedBeforeClock']['verifiedRuntime'] and r['preparedBeforeClock']['builtinBytes']>0
    s=r['startupMs']
    assert all(math.isfinite(n) for n in s.values())
    assert s['launch']==0<=s['pipe']<=s['spawned']<=r['traceMs'][0]['commit']
    if r['phasesCaptured']:
        channel260.check(r)
    else:
        channel260.previous.check(r)
        stamps=r['startupMs']
        assert r['updatedLaunch'] and 'compile' not in stamps
        assert 0<=stamps['preload']<=stamps['reader']<=stamps['firstLine']<=r['traceMs'][0]['start']
        assert [v['seq'] for v in r['traceMs']]==channel260.previous.SEQUENCES
        written=[t for t in r['traceMs'] if t['swapOffset'] is not None]
        assert len(written)>=2 and written[0]['seq']==2
        assert all(0<=t['swapOffset']<=t['end']-t['start']+.0003 for t in written)
        for t,work,start in zip(r['traceMs'],r['handler_ms'],r['handlerStartMs'],strict=True):
            assert t['commit']<=t['send']<=t['start']<=t['end']<=stamps['reaped']
            assert abs(t['commitToStart']-(t['start']-t['commit'])) < .0003
            assert abs(t['start']-r['traceMs'][0]['start']-start) < .0003
            assert abs(t['end']-t['start']-work)<.0003
            assert abs(t['commitToEnd']-t['end']+t['commit'])<.0003


def prime(root, cache):
    from arrival268 import module
    prepare=module(root,'observer_prepare').prepare
    recorder=channel260.harness.read_recorder(root)
    with patch.dict(os.environ, LOCALAPPDATA=str(cache)):
        node,why=recorder.runtime()
        assert node,why
        return prepare(recorder.SCRIPT,recorder.command(node),recorder.observer_env('235'))


def locked_trial(root, cache):
    import sys
    import apex
    from arrival269 import module
    observer_prepare=module(root,'observer_prepare')
    from contextlib import ExitStack
    original=observer_prepare.launch
    with ExitStack() as hold:
        def guarded(*a, **kw):
            return original(*a,**dict(kw,hold=hold))
        with patch.object(observer_prepare, 'launch', guarded), \
             patch.dict(sys.modules, {'apex.observer_prepare':observer_prepare}), \
             patch.object(apex, 'observer_prepare', observer_prepare, create=True):
            return channel260.trial(root,cache,True)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('control',type=Path)
    ap.add_argument('--reverse',action='store_true')
    ap.add_argument('--phases',action='store_true')
    ap.add_argument('--repeat',action='store_true')
    ns=ap.parse_args()
    root=channel260.harness.ROOT
    control=ns.control.resolve()
    assert (control/'apex/session_evidence.cjs').is_file()
    assert not control.samefile(root)
    order=['before','after','after','before']
    if ns.reverse:
        order=['after','before','before','after']
    output=DEST/(('stages' if ns.phases else 'win')+('-reverse' if ns.reverse else '')+'.json')
    if ns.repeat:
        assert not ns.phases
        output=output.with_name('repeat-'+output.name)
    assert not output.exists()
    rows=[]
    hook=channel260.HOOK if ns.phases else exterior_hook()
    with patch.object(channel260,'HOOK',flags(hook)), tempfile.TemporaryDirectory(prefix='apex269-win-') as d:
        prepared={b:prime(control if b=='before' else root,Path(d)/b) for b in order[:2]}
        try:
            for build in order:
                channel260.harness.progress(len(rows),4,'150 options, prepared Windows worker, '+build)
                r=locked_trial(control if build=='before' else root,Path(d)/build)
                rows.append(dict(build=build,preparedBeforeClock=prepared[build],phasesCaptured=ns.phases,**r))
                check(rows[-1])
        finally:
            with output.open('x',encoding='utf8') as f:
                json.dump(rows,f,indent=1,allow_nan=False)
    channel260.harness.progress(4,4,'196 generated publications, sequence checked')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions')
    main()
