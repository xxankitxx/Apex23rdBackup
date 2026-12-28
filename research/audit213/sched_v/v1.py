import ast,os,sys,json
os.environ["APEX_LAUNCH_MODE"]="live"
R="D:/ApexOptions"; sys.path.insert(0,R)
print("values",{k:repr(os.environ.get(k)) for k in ("APEX_THREAD_BOOST","APEX_SHADOW24")})
from apex import host_perf as h
import ctypes as C
k=C.WinDLL("kernel32"); k.GetCurrentThread.restype=C.c_void_p
L=[]; h.ensure_live_priority("apex.engine_main",L.append)
with h.live_dispatch("engine",L.append): print("level",k.GetThreadPriority(C.c_void_p(k.GetCurrentThread())))
print(L)
# the real conditions, cut from the sources by AST
from apex import config
for f,mark in (("apex/engine_main.py","APEX_SHADOW24"),("run_apex.py","APEX_SHADOW24"),("apex/gateway.py","APEX_SHADOW24")):
    for n in ast.walk(ast.parse(open(f"{R}/{f}",encoding="utf-8").read())):
        if isinstance(n,ast.If) and mark in ast.unparse(n.test):
            s=ast.unparse(n.test)
            class P:
                def stat(s): return type("s",(),{"st_mtime":9e12})
            print(f,n.lineno,s,"->",eval(s,{"os":os,"mode":"live","config":config,"pointer":P()}))
