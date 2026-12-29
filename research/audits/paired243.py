"""Alternate identical generated publications between Doc 242 and the revised observer."""
import json
from pathlib import Path
import sys
import tempfile
from compare242 import retry_progress
retry_progress()
from paired241 import compare, Recorder, ROOT, CASES, FIELDS, progress, make_script, stats


def reference():
    inputs={}
    for filename in ['paired','flat']:
        for run in json.loads((ROOT/f'docs/evidence242/{filename}.json').read_bytes()):
            inputs[run['case']]=next(t for t in run['trials'] if t['variant']=='after')
    return inputs


def run(original,out,cases,extra):
    node,why=Recorder.runtime()
    assert node,why
    cmd=Recorder.command(node)
    ref=reference()
    total=len(cases)*2*1201
    runs=[]
    with tempfile.TemporaryDirectory(prefix="pairs243-") as d:
        for case in cases:
            width,later,held=CASES[case]
            pat=Path(d)/(case+".cjs")
            make_script(pat,False,held)
            s=pat.read_text(encoding="utf8")
            assert s.count("gate && i%24===0")==1
            pat.write_text(s.replace("gate && i%24===0","gate"),encoding="utf8")
            def command(label):
                build=ROOT if label=='after' else original
                flags=extra if label=='after' else []
                return [node,*cmd[1:cmd.index(str(Recorder.SCRIPT))],*flags,str(pat),str(width),label,str(build),
                        "--inspect236","--samples","--matched",*(["--later"] if later else [])]
            for order in (["before","after"],["after","before"]):
                ts,measures=compare([command(v) for v in order],case+" · "+" / ".join(order),len(runs)*1201,total)
                for v,t in zip(order,ts,strict=True):
                    assert t['variant']==v and ref[case]['tradeCheck']==t['tradeCheck']
                    if v=="before":
                        assert ref[case]['proof']==t['proof'] and ref[case]['sourceHash']==t['sourceHash']
                    for key in FIELDS:assert t['proof'][key]==ref[case]['proof'][key]
                    print(case,v,stats(t['times'][:696 if held else 721]),flush=True)
                runs.append(dict(case=case,trials=ts,samples=measures))
                out.write_text(json.dumps(runs,separators=(',',':'))+'\n',encoding='utf8')
    progress(total,total,"Generated publication pairs checked")


if __name__=='__main__':
    if not __debug__:raise SystemExit('Assertions required')
    cases=[v for v in sys.argv[3:] if v in CASES] or ['wide','ten','held','flat']
    extras=[s for s in sys.argv[3:] if s.startswith('--')]
    assert extras in ([],['--max-opt=1'])
    run(Path(sys.argv[1]).resolve(),Path(sys.argv[2]),cases,extras)
