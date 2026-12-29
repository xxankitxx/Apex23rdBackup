"""Compare exact Doc 236 with the working tree in alternating blocks of 24.
Synthetic, private processes. Wall waiting is outside the timed calls.
"""
from pathlib import Path
import json
import sys
from observer236 import matched, Recorder
from observer_pairs235 import ROOT, TRACE, progress, stats


def main(original,output):
    node, reason=Recorder.runtime()
    assert node,reason
    flags=Recorder.command(node)[1:]
    flags=flags[:flags.index(str(Recorder.SCRIPT))]
    ref=next(t for t in json.loads((ROOT/'docs/evidence236/final1.json').read_bytes())['trials']
             if t['variant']=='after' and t['width']==8 and t['testDay']=='2026-12-23')
    def cmd(v):
        return [node,*flags,str(TRACE),'8',v,str(original if v=='before' else ROOT),'--inspect236','--samples']
    trials=[]
    groups={'before':[],'after':[]}
    for order in [('before','after'),('after','before'),('after','before'),('before','after')]:
        progress(len(trials),8,f"Matched {order[0]} first")
        for t in matched([cmd(k) for k in order]):
            assert len(t['times'])==721 and not t['profile']
            if t['variant']=='before':
                assert t['sourceHash']==ref['sourceHash'] and t['proof']==ref['proof']
            for k in ('inputs','accounts','snapshots','publications','checkpoints','gaps','normalizedFiles'):
                assert t['proof'][k]==ref['proof'][k],k
            trials.append(t)
            groups[t['variant']].extend(t['times'])
    report={k:stats(v) for k,v in groups.items()}
    output.write_text(json.dumps(dict(generated_only=True,matched=True,trials=trials,summary=report),
                                 separators=(',',':'))+'\n',encoding='utf8')
    progress(8,8,"All alternating blocks and digests matched")
    print(report)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    main(Path(sys.argv[1]),Path(sys.argv[2]))
