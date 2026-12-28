"""Mid-session start: a tracked book closes a trade / holds a request while the worker loads (no worker, fixture link)."""
import os,sys
which=sys.argv[1]; os.environ.update(APEX_PORT="9498",APEX_DATA="D:/ApexOptions/research/audit213/worker_v/doc210/drv",APEX_FAST="1",APEX_SUMMIT_LIVE="entry_plan_pressure")
sys.path[:0]=(["D:/ApexOptions/research/audit213/worker_v/copy"] if which=="copy" else [])+["D:/ApexOptions"]
from research.audits.doc210.test_live_session import *
from research.audits.doc210.test_isolated import *
e=observation(); link=LiveSessionTests.link(); link.buf=bytearray(B.SIZE); link.birth=B.time.monotonic_ns(); B.put(link.buf,B.HEART,0)
link.after_step(e,True,1.)                     # worker still loading
n="n01_ctl_flow"; pe=proposal(CALL); pe["t"]=e.now_s; e.books[n].ctl["pending_entry"]=pe
link.after_step(e,True,1.1)
e.now_s+=.1; e.ctx["now_s"]=e.now_s
B.put(link.buf,B.HEART,B.time.monotonic_ns())  # worker ready
link.after_step(e,True,1.2)
rows=[]
while (p:=B.read_one(link.buf)): rows.append((p[0],bool(p[1].get("restored"))))
print(which,B.__file__,"frames (seq, restored):",rows,"paused",link.paused,link.detail)
