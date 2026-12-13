import threading, time, urllib.request, sys
base="http://127.0.0.1:8810"
res=[]
def get(u, delay, tmo=120):
    time.sleep(delay); t=time.time()
    try:
        r=urllib.request.urlopen(base+u, timeout=tmo); b=r.read(); res.append((u,delay,r.status,len(b),round(time.time()-t,2), b[:60]))
    except Exception as e:
        res.append((u,delay,'ERR',repr(e)[:80],round(time.time()-t,2), b''))
T0=time.time()
jobs=[("/static/live/trade_card_8810.json",0),("/static/live/money_map_8810.json",0),("/static/live/agree_8810.json",0),
      ("/static/live/premium_hold_8810.json",0),("/static/live/indicators_8810.json",0),("/static/live/shadow_books_8810.json",0),
      ("/static/live/forecast_lab.json",0.5),("/api/state",1),("/static/panels.js",1),("/",1),("/api/state",5),("/static/live/agree_8810.json",10)]
# page-like: aborted fetches (4 s timeout) repeated, to see whether threads pile up
def pagelike(u, ms):
    while time.time()-T0 < 60 and not done.is_set():
        get(u,0,4); time.sleep(ms/1000)
done=threading.Event()
th=[threading.Thread(target=get,args=j) for j in jobs]
if len(sys.argv)>1:
    th+= [threading.Thread(target=pagelike,args=a) for a in (("/static/live/trade_card_8810.json",2500),("/static/live/agree_8810.json",1000),("/static/live/premium_hold_8810.json",2000),("/static/live/shadow_books_8810.json",5000),("/static/live/indicators_8810.json",10000),("/static/live/money_map_8810.json",15000))]
    def st():
        while time.time()-T0<60 and not done.is_set():
            get("/api/state",0,4); time.sleep(3)
    th.append(threading.Thread(target=st))
for t in th[:len(jobs)]: t.start()
for t in th[len(jobs):]: t.start()
for t in th[:len(jobs)]: t.join()
done.set()
for t in th: t.join()
print("total",round(time.time()-T0,1))
for r in sorted(res,key=lambda r:(r[0],r[1])): print(r)
