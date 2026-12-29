"""Generated observer checks against the exact Doc 236 source, isolated temporary files only."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from observer_pairs235 import ROOT, TRACE, stats, progress

sys.path.insert(0, str(ROOT))
from apex.evidence_recorder import Recorder


def detailed(script):
    # Keep the historical harness unchanged. Instrument only this private copy.
    src = TRACE.read_text(encoding="utf8")
    def change(a, b):
        nonlocal src
        assert src.count(a)==1, a
        src=src.replace(a,b)
    change("path.resolve(__dirname,'../..')",json.dumps(str(ROOT)))
    for rel in ('./observer_compare234.cjs','../../tests/observer187.cjs'):
        change("require('"+rel+"')","require("+json.dumps(str((TRACE.parent/rel).resolve()))+")")
    change('const observer=rig(', 'const opened=performance.now();const observer=rig(')
    change('let phase,last;', 'const boot=performance.now()-opened;let phase,last;')
    change('if(i>=warm){', 'if(i===0 || i>=warm){')
    change('times.push(elapsed);(i%4?repeat:full).push(elapsed);',
           'if(i>=warm){times.push(elapsed);(i%4?repeat:full).push(elapsed);}')
    change('out.phase=', 'out.cold=all.shift();out.boot=round(boot);out.phase=')
    change('[720,724,1068,1156]', '[720,724,1028,1031,1032,1033,1036,1060,1068,1156]')
    change('for(const [k,t] of Object.entries(row.phase)){',
           'for(const [k,t] of Object.entries(row.phase)){if(row.i===0){row.phase[k]=round(t);continue;}')
    # Same short integer dependency chain after each timed call. Keep the
    # result observable. This measures machine variation, not clock frequency.
    change("const all=[],times=[],full=[],repeat=[];", """
  const all=[],times=[],full=[],repeat=[];
  let sink=521;
  function reference(){
    const before=process.hrtime.bigint();
    let n=sink;
    for(let j=0;j<16000;j++) n=Math.imul(n,1664525)+1013904223|0;
    sink=n;
    return Number(process.hrtime.bigint()-before)/1000;
  }
  for(let i=0;i<80;i++) reference();""")
    change("if(profile)all.push({i,ms:", "if(profile)all.push({i,controlUs:round(reference()),ms:")
    change("out.slowest=all.sort", """out.control={sink,us:all.map(r=>r.controlUs)};
    out.slowest=all.sort""")
    script.write_text(src,encoding='utf8')


def run(args, folder):
    node, reason=Recorder.runtime()
    assert node, reason
    baseline=Path(args.original).resolve()
    cmd=Recorder.command(node)
    flags=cmd[1:cmd.index(str(Recorder.SCRIPT))]
    old_flags=['--max-old-space-size=96','--max-semi-space-size=16']
    if '--single-threaded' in flags:
        old_flags.append('--single-threaded')
    archive=json.loads((ROOT/'docs/evidence236/final1.json').read_bytes())
    script=TRACE
    if args.trace:
        script=folder/'focus.cjs'
        detailed(script)
    order=['before','after','after','before']
    if args.reverse:
        order=['after','before','before','after']
    cases=[(8,False)] if args.small else [(8,False),(8,True),(150,False)]
    if args.probe:
        order=['standard','eager','small','both','both','small','eager','standard']
        cases=[(8,False)]
    result=dict(generated_only=True,trials=[],summaries=[])
    for width,later in cases:
        ref=next(t for t in archive['trials'] if t['variant']=='after' and t['width']==width and
                 (t['testDay']=='2026-12-29')==later)
        groups={}
        for label in order:
            name=f"{width} options, {label}"+(" with depth" if later else "")
            progress(len(result['trials']),len(order)*len(cases),name)
            options=flags if label=='after' else old_flags
            if args.probe:
                options=[old_flags[0],'--max-semi-space-size='+('8' if label in ('both','small') else '16')]
                if label in ('both','eager'):
                    options.append('--no-lazy')
            start=time.perf_counter()
            output=subprocess.check_output([node,*options,str(script),str(width),label,
                str(ROOT if label=='after' else baseline),'--inspect236','--samples',
                *(['--later'] if later else []),*(['--trace'] if args.trace else [])],cwd=ROOT)
            t=json.loads(output)
            t['elapsed_s']=round(time.perf_counter()-start,3)
            assert t['variant']==label and len(t['times'])==721
            if label!='after':
                assert t['sourceHash']==ref['sourceHash'] and t['proof']==ref['proof']
            for field in ('inputs','accounts','snapshots','normalizedFiles','publications','checkpoints','gaps'):
                assert t['proof'][field]==ref['proof'][field],field
            groups.setdefault(label,[]).extend(t['times'])
            result['trials'].append(t)
            print(name,t['timed']['p50'],t['timed']['p99'],t['timed']['max'],
                  t.get('cold',{}).get('ms',''),t.get('boot',''),flush=True)
        result['summaries'].append(dict(width=width,later=later,**{k:stats(a) for k,a in groups.items()}))
    args.output.write_text(json.dumps(result,separators=(',',':'))+'\n',encoding='utf8')
    progress(len(result['trials']),len(result['trials']),'Verified all snapshot, account and journal digests')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('original',type=Path)
    p.add_argument('output',type=Path)
    for k in ('trace','small','reverse','probe'):
        p.add_argument('--'+k,action='store_true')
    with tempfile.TemporaryDirectory(prefix='probe237-') as td:
        run(p.parse_args(),Path(td))
