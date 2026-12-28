# real read loop via own stub socket; current source vs proposed fix 5, each launch mode; and check_priority's stub shown
import os,sys,threading,queue,re
R="D:/ApexOptions"; sys.path.insert(0,R)
mode,variant=sys.argv[1:]; os.environ["APEX_LAUNCH_MODE"]=mode
import socket
def no(*a,**k): raise AssertionError("network")
socket.socket.connect=no
import engineio,websocket,ctypes as C
from apex import host_perf,config
k=C.WinDLL("kernel32"); k.GetCurrentThread.restype=C.c_void_p
lvl=lambda:k.GetThreadPriority(C.c_void_p(k.GetCurrentThread()))
src=open(R+"/apex/feed_breeze.py",encoding="utf-8").read()
fn=src[src.index("def install_sync_dispatch"):src.index("def drop_stream")]
if variant=="fix":
    for a,b in ((' and os.name == "nt" and os.environ.get("APEX_LAUNCH_MODE") == "live":',':'),('elif os.name == "nt" and os.environ.get("APEX_LAUNCH_MODE") == "live":','else:')):
        assert fn.count(a)==1; fn=fn.replace(a,b)
L=[]; ns={"__name__":"apex.x","__package__":"apex","os":os,"log":L.append}
exec(fn,ns); host_perf.ensure_live_priority("apex.feed_breeze",L.append)
real=engineio.Client._read_loop_websocket
print(mode,variant,"install",ns["install_sync_dispatch"](),"wrapped",engineio.Client._read_loop_websocket is not real)
class S:
    def __init__(s): s.q=queue.Queue(); s.sent=[]; s.connected=True; s.q.put('0{"sid":"a","upgrades":[],"pingInterval":25000,"pingTimeout":20000}')
    def recv(s):
        x=s.q.get()
        if isinstance(x,Exception): raise x
        return x
    def send(s,d): s.sent.append(d)
    send_binary=send
    def settimeout(s,t): pass
    def close(s): s.connected=False; s.q.put(websocket.WebSocketConnectionClosedException("x"))
st=S(); websocket.create_connection=lambda *a,**kw:st
seen=[]; c=engineio.Client(); c.on("message",lambda d:seen.append((d,threading.get_ident(),lvl())))
c.connect("http://localhost:9499",transports=["websocket"])
for i in range(1000):
    if i%100==0: st.q.put("2")
    st.q.put("4m%d"%i)
import time; e=time.time()+8
while time.time()<e and (len(seen)<1000 or st.sent.count("3")<10): time.sleep(.01)
print(" order",[s[0] for s in seen]==["m%d"%i for i in range(1000)],"threads",len({s[1] for s in seen}),"levels",{s[2] for s in seen},"pongs",st.sent.count("3"))
st.q.put(websocket.WebSocketConnectionClosedException("drop")); c.read_loop_task.join(8)
print(" ended after drop",not c.read_loop_task.is_alive(),c.state,L); os._exit(0)
