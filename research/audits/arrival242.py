"""Recheck first held in both directions with fixed arithmetic around each callback."""
import json
from pathlib import Path
import sys
from unittest.mock import patch
from compare242 import retry_progress
retry_progress()
from arrival241 import HOOK, paced236, progress, ROOT, trial


def compare(original,out):
    measured=paced236.measured
    def capture(folder,root):
        r=measured(folder,root)
        probe=json.loads((folder/'reference.json').read_bytes())
        assert [i[0] for i in probe['extra']]==list(range(2,99,2))
        return dict(**r,control=probe)
    cases=['eight','no_tab']
    rows=[]
    with patch.object(paced236,"HOOK",HOOK),patch.object(paced236,"measured",capture):
        for case in cases:
            for v in ('after','before','before','after'):
                progress(len(rows),8,case+' · '+v+' · probe around callbacks')
                r=trial(original if v=='before' else ROOT,case,True)
                rows.append(dict(build=v,**r))
                print(case,v,r['handler_ms'][13],r['control']['extra'][13],flush=True)
                out.write_text(json.dumps(rows,separators=(',',':'))+'\n',encoding='utf8')
    progress(8,8,'392 ordered deliveries with controls')


if __name__=='__main__':
    if not __debug__:raise SystemExit('Assertions required')
    compare(Path(sys.argv[1]).resolve(),Path(sys.argv[2]))
