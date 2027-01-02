"""Doc 259. Generated 150-option Windows channel, 49 commits at 4 Hz per trial.

Use a scratch JS control as in channel258.py. Both builds share the current
Python recorder, commit event and simulated dashboard reader. No live inputs.
Run with --verify instead of a control to check an existing receipt.
"""
import argparse
import json
import math
from pathlib import Path
import re
import subprocess
from types import SimpleNamespace
import time
from unittest.mock import patch

import paced241 as harness


SEQUENCES = list(range(2, 99, 2))
COUNTERS = ('gaps', 'skipped', 'reordered', 'seqResets', 'ageRejected', 'inputRejected',
            'failures', 'snapshotFailures', 'detailFailures', 'restoreFailures')

# Keep paced236's synchronous readline boundary and timing.json format. Anchors
# are separate lines. The synthetic Date.now clock starts before Node launches,
# so input age includes startup and the harness lead, unlike handler duration.
HOOK = r"""
const lines=require('node:readline'), fs=require('node:fs'), path=require('node:path');
const create=lines.createInterface;
lines.createInterface=function(...args){
  const input=create.apply(this,args), emit=input.emit, samples=[], starts=[];
  let first;
  input.emit=function(name,...values){
    const seq=name==='line' && Number(values[0].split('\t',1)[0]);
    if(!seq)return emit.call(this,name,...values);
    const wall=Date.now(), t=process.hrtime.bigint();
    const result=emit.call(this,name,...values);
    const elapsed=Number(process.hrtime.bigint()-t)/1e6;
    first??=t;
    samples.push([seq,elapsed]);
    starts.push([seq,Number(t-first)/1e6,wall]);
    return result;
  };
  input.on('close',()=>{
    fs.writeFileSync(path.join(__dirname,'timing.json'),JSON.stringify(samples));
    fs.writeFileSync(path.join(__dirname,'starts.json'),JSON.stringify(starts));
  });
  return input;
};
"""


def trial(root, buffered=False):
    pipe = harness.pipe
    original = pipe.trial
    reads, sends = [], []

    class Reader(harness.StateBlob):
        def __init__(self, **kwargs):
            super().__init__(**kwargs)
            self.sequences = []
            reads.append(self.sequences)

        def read(self):
            seq, data = super().read()
            if data:
                self.sequences.append(seq)
            return seq, data

    class Recorder(harness.read_recorder(harness.ROOT)):
        def _send(self, proc, sequence, data, extra):
            start = time.perf_counter()
            super()._send(proc, sequence, data, extra)
            sends.append((sequence, round((time.perf_counter() - start) * 1000, 4)))

    def measured(directory, width, poll):
        result = original(directory, width, poll)
        folder = Recorder.directory()  # still inside paced236's temporary config
        snap = json.loads((folder / 'current.json').read_bytes())
        health = {k: snap['health'][k] for k in ('sequence', *COUNTERS)}
        journal = (folder / (pipe.DAY + '.jsonl')).read_bytes().splitlines()
        vectors = [dict(stage=v['stage'], sequence=v['sequence'], holding=v['holding'])
                   for line in journal for v in json.loads(line).get('vectors', [])
                   if v['stage'] in ('before', 'signal', 'fill', 'sale') and not v.get('missing')]
        starts = json.loads((directory / 'starts.json').read_bytes())
        return dict(**result, health=health, vectors=vectors,
                    handlerSeq=[s for s, _, _ in starts],
                    handlerStartMs=[round(t, 4) for _, t, _ in starts],
                    syntheticAgeMs=[wall - pipe.BASE * 1000 - (s // 2 - 1) * 250
                                    for s, _, wall in starts])

    # observer_pipe235 supplies its own Popen. Route only the updated
    # trial through Recorder._launch without replacing subprocess globally.
    def launch(*args, **options):
        assert options.pop('stdin') == subprocess.PIPE
        return Recorder._launch(*args, **options)
    runtime = SimpleNamespace(**vars(subprocess))
    if buffered:
        runtime.Popen = launch
    gateway = harness.read_gateway(harness.ROOT)
    with patch.object(pipe, 'subprocess', runtime), \
         patch.object(harness, 'read_recorder', lambda _: Recorder), \
         patch.object(harness, 'read_gateway', lambda _: gateway), \
         patch.object(harness, 'StateBlob', Reader), \
         patch.object(harness.paced236, 'HOOK', HOOK), patch.object(pipe, 'trial', measured):
        result = harness.trial(root, 'wide', True)
    # paced241 constructs the recorder's reader first, then the independent tab.
    source, tab = reads
    return dict(**result, updatedLaunch=buffered, readSeq=source, tabSeq=tab, sentSeq=[s for s, _ in sends],
                sendMs=[ms for _, ms in sends])


def check(row):
    assert row['generated_only'] and row['ready'] and row['poll'] and row['width'] == 150
    assert row['sent'] == row['seen'] == 49 and row['books'] == 8
    assert row['readSeq'] == row['sentSeq'] == row['handlerSeq'] == SEQUENCES
    assert row['gaps'] == 0 and row['health']['sequence'] == SEQUENCES[-1]
    assert all(row['health'][k] == 0 for k in COUNTERS)
    tab = row['tabSeq']
    assert 40 <= len(tab) == row['distinctTabStates']
    assert tab == sorted(set(tab)) and set(tab) <= set(SEQUENCES)
    assert [v['stage'] for v in row['vectors']] == ['before', 'signal', 'fill', 'sale']
    before, signal, fill, sale = row['vectors']
    assert before['sequence'] in SEQUENCES and before['sequence'] <= signal['sequence']
    # The sale vector uses the final held quote (66). The trade first appears
    # on the next publication (68), which is outside the held slice [13:33].
    assert [signal['sequence'], fill['sequence'], sale['sequence']] == [26, 28, 66]
    assert [v['holding'] for v in row['vectors']] == [False, False, True, True]
    for k in ('writeMs', 'toSendMs', 'afterReturnMs', 'sendMs', 'handlerStartMs',
              'handler_ms', 'syntheticAgeMs'):
        assert len(row[k]) == 49 and all(map(math.isfinite, row[k])), k
        if k not in ('afterReturnMs', 'syntheticAgeMs'):
            assert min(row[k]) >= 0, k
    starts = row['handlerStartMs']
    assert starts[0] == 0
    for i in range(48):
        assert starts[i] + row['handler_ms'][i] <= starts[i + 1] + .0002
    print(row['build'], 'handler', harness.stats(row['handler_ms']),
          'held', harness.stats(row['handler_ms'][13:33]),
          'peak send ms', max(row['sendMs']), 'tab misses', sorted(set(SEQUENCES) - set(tab)), flush=True)


def main():
    if not __debug__:
        raise SystemExit('Run with assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('control', nargs='?', type=Path)
    parser.add_argument('--reverse', action='store_true')
    parser.add_argument('--stem', default='channel', help='Fresh filename stem under docs/evidence259')
    parser.add_argument('--verify', action='store_true', help='Read only, no benchmark')
    parser.add_argument('--buffered', action='store_true', help='Use updated Windows launch for the after arm')
    args = parser.parse_args()
    if not re.fullmatch('[A-Za-z0-9_-]+', args.stem):
        parser.error('Use only letters, digits, underscores and dashes for --stem')
    root = harness.ROOT
    dest = root / 'docs/evidence259' / (args.stem + ('-reverse' if args.reverse else '') + '.json')
    order = ['after', 'before', 'before', 'after'] if args.reverse else ['before', 'after', 'after', 'before']
    if args.verify:
        if args.control:
            parser.error('Omit the control when verifying')
        rows = json.loads(dest.read_bytes())
        assert [r['build'] for r in rows] == order
        for row in rows:
            assert row.get('updatedLaunch',False) == (args.buffered and row['build']=='after')
            check(row)
        return
    if not args.control:
        parser.error('Provide a scratch control directory')
    control = args.control.resolve()
    script = 'apex/session_evidence.cjs'
    assert (control / script).is_file() and not (control / script).samefile(root / script)
    dest.parent.mkdir(exist_ok=True)
    rows = []
    with dest.open('x', encoding='utf8') as output:
        try:
            for build in order:
                harness.progress(len(rows), 4, '150 options, generated Windows channel, ' + build)
                rows.append(dict(build=build, **trial(control if build == 'before' else root, args.buffered and build=='after')))
                check(rows[-1])
        finally:
            json.dump(rows, output, indent=2, allow_nan=False)
            output.write('\n')
    harness.progress(4, 4, '196 ordered worker publications checked')


if __name__ == '__main__':
    main()
