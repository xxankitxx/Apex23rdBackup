# Prints the shape of one held evidence record near a given time.
import ctypes;ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,sys,re
from datetime import datetime
sys.stdout.reconfigure(encoding='utf-8')
T=datetime.fromisoformat('2026-12-24T'+sys.argv[1]+'+05:30').timestamp()
rx=re.compile(r'"at":([0-9.]+)')
with open('D:/ApexOptions/data/evidence/2026-12-24.jsonl',encoding='utf8') as f:
    for l in f:
        m=rx.search(l[:600])
        if m and float(m.group(1))>=T:
            r=json.loads(l);break
def show(o,d=0,k=''):
    pad='  '*d
    if isinstance(o,dict):
        print(f'{pad}{k}: dict {len(o)}')
        for a,b in list(o.items())[:60]: show(b,d+1,a)
    elif isinstance(o,list):
        s=json.dumps(o,ensure_ascii=False)
        print(f'{pad}{k}: list {len(o)} {s[:260]}')
    else: print(f'{pad}{k}: {json.dumps(o,ensure_ascii=False)[:160]}')
print(len(l)); show(r)
