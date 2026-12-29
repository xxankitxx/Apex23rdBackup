"""Test the production poller with a 4 Hz generated stream, private disk and no live gateway."""
from pathlib import Path
import json
import sys
import tempfile
from unittest.mock import patch

import paced236
from observer_pipe235 import trial, Recorder
from observer_pairs235 import ROOT, progress, stats


def run(baseline, output):
    node, reason=Recorder.runtime()
    assert node, reason
    # All source changes in Doc 238 are JS only. The Python transport is shared.
    trials=[]
    for width in (150,10,8):
        for build in ('before','after','after','before'):
            progress(len(trials),12,f'{width} options · {build} · real 200 ms poll')
            with tempfile.TemporaryDirectory(prefix='paced238-') as folder:
                with patch.object(paced236,'trial',lambda directory,unused,poll:trial(directory,width,poll)):
                    data=paced236.measured(Path(folder),baseline if build=='before' else ROOT)
                assert data['width']==width and data['seen']==data['sent']==49
                assert data['gaps']==0 and data['books']==8
                data.update(build=build,steady=stats(data['handler_ms'][1:]))
                trials.append(data)
                print(width,build,data['steady'],flush=True)
                output.write_text(json.dumps(trials,indent=2)+'\n',encoding='utf8')
    progress(12,12,'Checked 588 ordered updates, all account clocks and entry-to-sale records')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    run(Path(sys.argv[1]).resolve(),Path(sys.argv[2]))
