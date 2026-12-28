# engine_main: does the FEED_SYNC_DISPATCH gate suppress the boost? run real main() with stubs
import os,sys
sys.path.insert(0,"D:/ApexOptions"); os.environ["APEX_LAUNCH_MODE"]="live"; os.environ["APEX_SHADOW24"]="0"
import ctypes as C
k=C.WinDLL("kernel32"); k.GetCurrentThread.restype=C.c_void_p
from apex import engine_main as e
import builtins,io
L=[]; e.log=L.append; e.open=lambda *a,**kw:io.StringIO()
e.Table=e.StateBlob=lambda *a,**kw:None
class En:
    def __init__(s,*a): pass
    def run(s): L.append("level %d"%k.GetThreadPriority(C.c_void_p(k.GetCurrentThread())))
e.Engine=En; sys.argv=["x","live"]
for f in (True,False):
    L.clear(); e.config.FEED_SYNC_DISPATCH=f; e.main(); print(f,L)
