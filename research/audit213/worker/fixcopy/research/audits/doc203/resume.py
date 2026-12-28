import os,time,sys,psutil,json,subprocess as sp
from pathlib import Path
b=Path('data/replay/batch/doc203').resolve()
def state():return json.loads((b/'status.json').read_bytes())
for i in range(90):
 if not state()['running']: break
 time.sleep(2)
assert not state()['running'] and not state()['done']
assert len(state()['failed'])==16
for r in state()['failed'].values():
 t=b/'sessions'/r
 assert (t/'worker.py').is_file() and not (t/'finished.json').exists()
(b/'pilot.json').write_text(json.dumps(state()))
(b/'stop').rename(b/'pilot_stop')
print('Starting with independently dated inputs',flush=True)
sys.argv=['research/audits/doc203/drive.py',sys.argv[1]]
import runpy
runpy.run_path(sys.argv[0],run_name='__main__')
