"""Windows live state channel test. Generated quotes and private mapping names only.
The same current Python recorder, commit event and gateway reader surround both Node versions.
Run with the scratch JS directory made by check258.py --restore NEW_FOLDER.
"""
import json
from pathlib import Path
import sys
from unittest.mock import patch
import paced241 as harness


def run(control,reverse=False):
    root = harness.ROOT
    script = 'apex/session_evidence.cjs'
    assert (control / script).exists() and not (control / script).samefile(root / script)
    out = root / 'docs/evidence258'
    out.mkdir(exist_ok=True)
    cls, gateway = harness.read_recorder(root), harness.read_gateway(root)
    rows = []
    dest = out/('channel-reverse.json' if reverse else 'channel.json')
    order = ('after','before','before','after') if reverse else ('before','after','after','before')
    with patch.object(harness,'read_recorder',lambda _: cls), patch.object(harness,'read_gateway',lambda _: gateway):
        for build in order:
            harness.progress(len(rows),4,'150 options, live commit event with generated input, '+build)
            result = harness.trial(control if build == 'before' else root,'wide',True)
            rows.append(dict(build=build,**result))
            print(build, 'whole', harness.stats(result['handler_ms']),
                  'held',harness.stats(result['handler_ms'][13:33]),flush=True)
            dest.write_text(json.dumps(rows,indent=2)+'\n',encoding='utf8')
    harness.progress(4,4,'Four isolated signal and recorder tests complete')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions')
    run(Path(sys.argv[1]).resolve(),'--reverse' in sys.argv[2:])
