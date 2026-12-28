# The Forecast class of rig/build_tape.py alone (before and after my change), over the raw ledger: how many panels hold one contract twice, and is the kept row the newest record?
import json,sys,types,re,collections
sys.stdout.reconfigure(encoding='utf-8')
FCALL=[]
for l in open('D:/ApexOptions/data/paper/forecasts_2026-12-24.jsonl',encoding='utf-8'):
    r=json.loads(l)
    if isinstance(r.get('forecast'),dict) and 1798085700<=r['issued_t']<=1798094900:FCALL.append(r)
FCALL.sort(key=lambda r:r['issued_t'])
def run(path):
    src=open(path,encoding='utf-8').read();a=src.index('class Forecast:');b=src.index('# ----',a)
    eng=types.SimpleNamespace(now_s=0,books={'conductor':types.SimpleNamespace(pos=None)},ctx=dict(by_key={}),w0='2026-12-29')
    g=dict(FC=FCALL,eng=eng,cm=types.SimpleNamespace(BOOK='conductor'));exec(src[a:b],g);F=g['Forecast']();F.last={}
    dup=n=0;stale=0;first=None
    for s in range(int(FCALL[0]['issued_t'])+1,int(FCALL[-1]['issued_t'])):
        eng.now_s=s;p=F.panel();n+=1;c=collections.Counter((x['strike'],x['side']) for x in p['rows'])
        if any(v>1 for v in c.values()):dup+=1
        else:
            for x in p['rows']:
                k='%d|%s'%(x['strike'],x['side'])
                best=max((r for r in FCALL[max(0,F.i-60):F.i] if r['instrument'].endswith(k)),key=lambda r:r['issued_t'],default=None)
                if best and (best['forecast']['pT']['300'],best['forecast']['pA']['300'])!=(x['up'],x['down']):stale+=1
    return n,dup,stale
print('before (seconds, with a double, not the newest):',run('before_fix/build_tape.py'));print('after:',run('../../rig/build_tape.py'))
ex=collections.Counter(r['instrument'].split('|')[2] for r in FCALL if r['instrument'].count('|')==4);print('expiries among the long names:',dict(ex))
# minute rows: which flat minutes lack a side
from datetime import datetime,timezone,timedelta
hm=lambda t:datetime.fromtimestamp(t,timezone(timedelta(hours=5.5))).strftime('%H:%M:%S')
out=[]
for l in open('D:/ApexOptions/data/paper/readings_2026-12-24.jsonl',encoding='utf-8'):
    r=json.loads(l);t=r['ts']
    if any(hm(t)>=a and hm(t)<=b for a,b in (('09:24:00','09:29:00'),('09:46:00','10:00:30'))):
        f=r.get('forecast') or {};out.append((hm(t),[s for s in ('CE','PE') if not (f.get(s) or {}).get('strike')],r.get('held') is not None))
print('minute rows without one side while flat:',[x for x in out if x[1]]);print('rows looked at',len(out))
