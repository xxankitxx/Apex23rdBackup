"""A second 4 Hz diagnostic with CPU counters on a private worker only.

Additional test clocks have costs, so never merge these rows with externally
timed, untouched workers or use them as benchmarks for the UI.
"""
import json
from pathlib import Path
import tempfile
import argparse
from unittest.mock import patch

import channel260
import channel268


def instrument():
    source = channel260.HOOK
    before = "const f=calc.next(s,'CE',null,seq,worker,repeat);"
    injection = """
    const target="""+json.dumps(before)+""";
    if(source.split(target).length!==2)throw Error('score timing boundary changed');
    source=source.replace(target,
        "const check=process.threadCpuUsage();"+target+"tm.scoreThread=process.threadCpuUsage(check);");
"""
    source=source.replace('    startup.compile=now();',injection+'    startup.compile=now();')
    source=source.replace("    const wall=Date.now(), at=now();",
                          "    const cpu=process.threadCpuUsage(),wall=Date.now(), at=now();")
    source=source.replace("    trace.push([seq,at,end,globalThis.__timing260]);",
                          "    globalThis.__timing260.cpu268=process.threadCpuUsage(cpu);\n"
                          "    trace.push([seq,at,end,globalThis.__timing260]);")
    return source.replace("  return {seq,at,end,phases,", """
  const ms=c=>c?(c.user+c.system)/1000:null;
  return {seq,at,end,phases,threadMs:ms(tm.cpu268),scoreThreadMs:ms(tm.scoreThread),""")


def run(control):
    file=channel268.DEST/'scores.json'
    assert not file.exists()
    roots={'before':control,'after':channel260.harness.ROOT}
    assert not control.samefile(roots['after'])
    rows=[]
    with tempfile.TemporaryDirectory(prefix='apex268-scores-') as tmp, patch.object(channel260,'HOOK',channel268.flags(instrument())):
        prepared={k:channel268.prime(p,Path(tmp)/k) for k,p in roots.items()}
        for i,k in enumerate(('after','before','before','after')):
            channel260.harness.progress(i,4,'4 Hz generated states with thread CPU counters')
            trial=channel268.locked_trial(roots[k],Path(tmp)/k)
            record=dict(build=k,phasesCaptured=True,preparedBeforeClock=prepared[k],**trial)
            channel268.check(record)
            assert all(t['threadMs']>=0 and t['scoreThreadMs']>=0 for t in record['traceMs'])
            rows.append(record)
    file.write_text(json.dumps(rows,indent=1,allow_nan=False),encoding='utf8')
    channel260.harness.progress(4,4,'196 publications, full sequence and CPU coverage checked')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('control',type=Path)
    run(parser.parse_args().control.resolve())
