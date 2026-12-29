"""Real observer pipe at 200 ms poll. Public inputs are synthesized at 4 Hz."""
import json
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

from observer_pairs235 import ROOT, progress, stats
from observer_pipe235 import Recorder
from paced236 import measured


if __name__ == "__main__":
    before=Path(sys.argv[1]).resolve()
    node, reason=Recorder.runtime()
    assert node, reason
    actual=Recorder.command
    order=['after','before','before','after'] if '--reverse' in sys.argv else ['before','after','after','before']
    for i,kind in enumerate(order):
        progress(i,len(order),'4 Hz latest state, 8 options, '+kind)
        def launch(node):
            args=actual(node)
            if kind=='before':
                args=['--max-semi-space-size=16' if x.startswith('--max-semi-space-size=') else x for x in args]
            return args
        with tempfile.TemporaryDirectory(prefix='paced237-') as folder, patch.object(Recorder,'command',launch):
            r=measured(Path(folder),before if kind=='before' else ROOT)
            assert r['sent']==r['seen']==49 and r['books']==8 and r['gaps']==0
            print(json.dumps(dict(build=kind,**r,flags=launch(node)[1:launch(node).index(str(Recorder.SCRIPT))],
                                  steady=stats(r['handler_ms'][1:]))),flush=True)
    progress(len(order),len(order),'196 states, checked sequence and paired startup intervals')
