import ctypes;ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,sys
want=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 1
from datetime import datetime,timezone,timedelta
T=datetime.fromisoformat('2026-12-24T'+want+'+05:30').timestamp()
k=0
import re
rx=re.compile(r'"at":([0-9.]+)')
with open('D:/ApexOptions/data/evidence/2026-12-24.jsonl',encoding='utf8') as f:
    for l in f:
        m=rx.search(l[:400])
        if not m: continue
        if float(m.group(1))>=T:
            print(l[:6000]); print(len(l)); k+=1
            if k>=n: break
