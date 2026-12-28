# feed the sample to the observer without a server, then look at the six rows
import sys, time, json, os; sys.path.insert(0, "D:/ApexOptions"); sys.stdout.reconfigure(encoding='utf-8')
from apex import preview_server as P
P.SHOW_FROM_KEEP=P.SHOW_FROM
t=time.time(); s=P.Session(8846)
while not s.ready.is_set(): time.sleep(.5)
print('ready after', round(time.time()-t,1), 's  fault', s.fault, 'observer', s.obs.running)
time.sleep(6)
b=s.obs.packet(); print('packet', b and len(b))
if b:
    e=json.loads(b); json.dump(e, open("D:/ApexOptions/research/ui30/build/B6_work/ev_sample.json","w",encoding="utf-8"), ensure_ascii=False)
    print({k:(v if not isinstance(v,(dict,list)) else type(v).__name__+str(len(v))) for k,v in e.items()})
print(open(os.path.join(s.root,'observer.log'),encoding='utf-8',errors='replace').read()[-1500:])
json.dump(json.loads(s.text), open("D:/ApexOptions/research/ui30/build/B6_work/st_sample.json","w",encoding="utf-8"), ensure_ascii=False)
s.stop()
