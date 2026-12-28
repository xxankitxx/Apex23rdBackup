from pathlib import Path
import json,sys,psutil,time
b=Path('data/replay/batch/doc203').resolve()
s=json.loads((b/'status.json').read_bytes()); jobs=[]
for key,(pid,day,run) in s['running'].items():
 p=psutil.Process(pid)
 assert p.name().lower()=='python.exe' and (b/'sessions'/run/'worker.py').is_file() and str(b/'sessions'/run/'worker.py') in p.cmdline()
 jobs.append(p)
for p in jobs:p.nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
if len(sys.argv)>1:
 t=b/'control.next';t.write_text(json.dumps({'workers':int(sys.argv[1])}));t.replace(b/'control.json')
print('Priorities set on',len(jobs),'verified campaign processes')

