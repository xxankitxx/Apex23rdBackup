"""Profile generated states offline. Only aggregated function names are retained."""
import json
import sys
import subprocess
import tempfile
from pathlib import Path
from collections import Counter

root=Path(__file__).resolve().parents[2]
folder=root/'docs/evidence269'
name=sys.argv[2]
assert name in ('sampleOld','sampleNew')
control=Path(sys.argv[1]).resolve() if name=='sampleOld' else root
with tempfile.TemporaryDirectory(prefix='apex269-cpu-') as tmp:
    subprocess.run(['node','--cpu-prof','--cpu-prof-dir='+tmp,'--cpu-prof-interval=750',
                    '--max-old-space-size=96','--max-semi-space-size=16','tests/bench269.cjs',
                    str(control),name,'150@5','--same'],check=True,cwd=root)
    path,=Path(tmp).glob('*.cpuprofile')
    data=json.loads(path.read_bytes())
    direct=Counter()
    for node in data['nodes']:
        f=node['callFrame']
        label=f['url'].replace('\\','/').split('/')[-1]
        if not (label.endswith('.js') or label.endswith('.cjs')):label='runtime'
        direct[label+':'+(f['functionName'] or '(anonymous)')]+=node.get('hitCount',0)
    with (folder/(name+'-cpu.json')).open('x',encoding='utf8') as f:
        json.dump(dict(samples=len(data['samples']),selfHits=dict(direct.most_common())),f,indent=1)
    print(direct.most_common(12))
