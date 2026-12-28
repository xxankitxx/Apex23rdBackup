"""Repeat misclassified, interrupted frame scan and recalculate its ledger."""
from ledger import *
import psutil,frames,time
d=sys.argv[1]
psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
assert d in read(B/'inventory.json')
p=F/(d+'.json');old=read(p)
assert any('WinError' in str(x['damage']) for x in old['parts'])
atomic(F/(d+'.superseded.json'),old)
def stage(i,text):
    if os.environ.get('CODEX_ACTIVITY_FILE'):
        atomic(Path(os.environ['CODEX_ACTIVITY_FILE']),dict(completed=i,total=1,stage=text))
frames.day(d,0,stage)
v=read(p)
assert [x['sha256']for x in old['parts']]==[x['sha256']for x in v['parts']]
assert v['packets']>old['packets']
summarize(d,B/'ledger')
print('rescan',d,old['packets'],v['packets'],v['afterTape'],[x['damage'] for x in v['parts']])
stage(1,d+' · tape and dependent account paths recomputed')
