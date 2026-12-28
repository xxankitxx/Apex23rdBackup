"""A bounded, low priority recovery after the Windows power-off. No old PID is touched."""
from pathlib import Path
import time,sys,os,psutil,json,hashlib
here=Path(__file__).resolve().parent
codebase=here.parents[2]/'data/replay/batch/doc203'
# Use the exact driver initialization and process launcher without its date queue.
import ast
tree=ast.parse((here/'drive.py').read_text('utf8'))
nodes=[]
for step in tree.body:
    if isinstance(step,ast.Assign) and isinstance(step.targets[0],ast.Name) and step.targets[0].id=='inventory':break
    nodes.append(step)
exec(compile(ast.Module(nodes,type_ignores=[]),'drive.py','exec'))
assert codebase==base
frozen=read(base/'freeze2.json')
for path,digest in frozen['files'].items():assert hashlib.sha256((base/path).read_bytes()).hexdigest()==digest,path
ledger=[(json.loads(line)['day'],line) for line in (seed/'days.jsonl').read_bytes().splitlines(keepends=True) if line.strip()]
days=sys.argv[2:]
assert days and len(set(days))==len(days) and len(days)<=4 and not (base/'stop').exists()
proc_status=base/'recovery.json'
if proc_status.exists():
    prev=read(proc_status)
    assert not prev['running']
    done=prev['done']
else:done={}
assert not any((base/'sessions'/r/'finished.json').exists() for day,r in done.items() if day in days)
assert all(read(base/'inventory.json')[d]['eligible'] for d in days)
failed={};active={};pending=days[:];start=time.time();deadline=None
def publish():
    s=state();atomic(proc_status,s)
    if 'CODEX_ACTIVITY_FILE' in os.environ:
        atomic(Path(os.environ['CODEX_ACTIVITY_FILE']),dict(completed=len(done),total=len(days),stage=f"{len(active)} dates in progress · low priority · {s['freeMB']} MiB available"))
power=PowerGate()
while pending or active:
    collect();publish()
    if pending and not power.ready():
        if 'CODEX_ACTIVITY_FILE' in os.environ:
            atomic(Path(os.environ['CODEX_ACTIVITY_FILE']),dict(completed=len(done),total=len(days),stage=power.reason))
    elif pending and len(active)<4 and psutil.virtual_memory().available>3200*2**20 and shutil.disk_usage(base).free>5e9:
        spawn(pending.pop(0))
    time.sleep(2 if pending else 12)
publish()
print('Completed',done,'exceptions',failed)
sys.exit(int(bool(failed)))
