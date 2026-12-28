import os,sys,subprocess
R="D:/ApexOptions"; H=R+"/research/audit213/sched_v"
if len(sys.argv)>1:
    sys.path.insert(0,R)
    variant,block,start=sys.argv[1:]
    import ctypes as C
    k=C.WinDLL("kernel32"); k.GetCurrentThread.restype=k.GetCurrentProcess.restype=C.c_void_p
    cl=lambda:hex(k.GetPriorityClass(C.c_void_p(k.GetCurrentProcess())))
    if block=="1": sys.modules["psutil"]=None
    src=open(R+"/apex/host_perf.py",encoding="utf-8").read()
    if variant=="fix":
        a=open(R+"/research/audit213/sched/fix_S4_old.txt").read().strip("\n"); b=open(R+"/research/audit213/sched/fix_S4_new.txt").read().strip("\n")
        assert src.count(a)==1; src=src.replace(a,b)
    ns={"__name__":"hp"}; exec(compile(src,"hp","exec"),ns)
    L=[]; b=cl(); ns["ensure_live_priority"]("apex.feed_breeze",L.append)
    with ns["live_dispatch"]("websocket",L.append): t=k.GetThreadPriority(C.c_void_p(k.GetCurrentThread()))
    print(variant,"nopsutil" if block=="1" else "psutil",start,b,"->",cl(),"thread",t,L); sys.exit()
env=dict(os.environ,APEX_LAUNCH_MODE="live",APEX_PORT="9499",APEX_DATA=H+"/data")
for v in ("now","fix"):
    for b in "01":
        for n,f in (("ABOVE",0x8000),("HIGH",0x80),("BELOW",0x4000)):
            r=subprocess.run([sys.executable,"-B",__file__,v,b,n],env=env,creationflags=f|0x08000000,capture_output=True,text=True); print((r.stdout+r.stderr).strip())
