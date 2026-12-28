import json,gzip,sys
from rebuild import load,T
dd,hh,w=sys.argv[1],sys.argv[2],float(sys.argv[3]) if len(sys.argv)>3 else 8
day,op,E,P=load(dd)
from datetime import datetime
c=datetime.fromisoformat(f'{day}T{hh}+05:30').timestamp()
X=[]
for r in P:
    if c-w<=r[1]<=c+w: X.append((r[1],'  packet  stamp '+T(r[6])+f' ({r[1]-r[6]:+.2f}) px {r[2]} ttq {r[5]}'))
for r in E:
    if c-w<=r[1]<=c+w: X.append((r[1],f'ROW seq {r[3]} halted {r[8]} rec {r[6]["soft"]} gaps {r[14]} d {r[12]} '+(json.dumps({k:r[13].get(k) for k in ("fut","watch_s","gaps","speed")}) if r[13] is not None else 'no breakdown')))
for t,x in sorted(X): print(T(t)+f'{t%1:.3f}'[1:],x[:230])
