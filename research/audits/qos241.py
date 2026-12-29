"""Windows scheduling diagnostic. Only private generated Node children are tagged.
Identical current code, production priority. Alternating 24-update blocks.
"""
import ctypes as C
from ctypes import wintypes as W
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from observer241 import ROOT, Recorder, progress, make_script, stats, counters, FIELDS, CASES

k=C.WinDLL("kernel32",use_last_error=True)
def fn(name,*args,restype=W.BOOL):
    f=getattr(k,name)
    f.argtypes=args
    f.restype=restype
    return f

query=fn("QueryProcessCycleTime",W.HANDLE,W.LPVOID)
get=fn("GetProcessInformation",W.HANDLE,C.c_int,W.LPVOID,W.DWORD)
set_info=fn("SetProcessInformation",W.HANDLE,C.c_int,W.LPVOID,W.DWORD)
priority=fn("GetPriorityClass",W.HANDLE,restype=W.DWORD)
times=fn("GetProcessTimes",W.HANDLE,*[W.LPVOID]*4)


def snapshot(child):
    cpu=[C.c_ulonglong() for _ in range(5)]
    handle=W.HANDLE(int(child._handle))
    assert times(handle,*(C.byref(t) for t in cpu[:4]))
    assert query(handle,C.byref(cpu[4]))
    return cpu[4].value,cpu[2].value+cpu[3].value


def policy(child,tag):
    h=W.HANDLE(int(child._handle))
    st=(W.DWORD*3)(1,0,0)
    assert get(h,4,C.byref(st),C.sizeof(st))
    initial=list(st)
    if tag=="high":
        st[1]|=1
        st[2]&=~1
        assert set_info(h,4,C.byref(st),C.sizeof(st)),C.get_last_error()
    assert get(h,4,C.byref(st),C.sizeof(st))
    assert priority(h)==subprocess.BELOW_NORMAL_PRIORITY_CLASS
    assert (st[1]&1,st[2]&1)==(int(tag=="high"),0)
    return dict(policy=tag,initial=initial,effective=list(st),priority=priority(h),blocks=[])


def pair(command,labels):
    workers=[]
    samples=[]
    try:
        with counters(samples,True):
            for _ in labels:
                workers.append(subprocess.Popen(command,cwd=ROOT,stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                    creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS,text=True))
            for w in workers:assert w.stdout.readline().strip()=="ready 0"
            trials=[policy(w,label) for w,label in zip(workers,labels,strict=True)]
            for block,start in enumerate(range(0,1201,24)):
                for i in ([0,1] if block%2==0 else [1,0]):
                    w=workers[i]
                    cycles,cpu=snapshot(w)
                    now=time.perf_counter_ns()
                    w.stdin.write("continue\n")
                    w.stdin.flush()
                    msg=w.stdout.readline()
                    duration=time.perf_counter_ns()-now
                    c2,u2=snapshot(w)
                    if start==1200:
                        trials[i]["result"]=json.loads(msg)
                        w.stdin.close()
                        assert w.wait(timeout=10)==0
                    else:
                        assert msg.strip()==f"ready {start+24}"
                        trials[i]["blocks"].append([start,round(duration/1e6,3),c2-cycles,(u2-cpu)/10000])
        return dict(trials=trials,samples=samples)
    finally:
        for w in workers:
            if w.poll() is None:
                w.terminate()
                w.wait(timeout=10)


def run(output,cases):
    node,why=Recorder.runtime()
    assert node,why
    cmd=Recorder.command(node)
    ref={x['case']:x for x in json.loads((ROOT/'docs/evidence240/ten1.json').read_bytes())['trials'] if x['variant']=='after'}
    results=[]
    with tempfile.TemporaryDirectory(prefix="qos241-") as d:
        for case in cases:
            width,later,held=CASES[case]
            path=Path(d)/(case+".cjs")
            make_script(path,False,held)
            command=[node,*cmd[1:cmd.index(str(Recorder.SCRIPT))],str(path),str(width),'after',str(ROOT),
                     '--inspect236','--samples','--matched',*(['--later'] if later else [])]
            for labels in [["auto","high"],["high","auto"]]:
                progress(len(results),len(cases)*2,case+" · "+" / ".join(labels))
                entry=pair(command,labels)
                for z in entry["trials"]:
                    result=z['result']
                    assert result['tradeCheck']==ref[case]['tradeCheck']
                    for f in FIELDS:assert result['proof'][f]==ref[case]['proof'][f]
                    print(case,z['policy'],stats(result['times'][:696 if held else 721]),flush=True)
                results.append(dict(case=case,**entry))
                output.write_text(json.dumps(results,separators=(',',':'))+'\n',encoding='utf8')
    progress(len(results),len(results),'Private workers exited · scheduling setting discarded')


if __name__=='__main__':
    if not __debug__:raise SystemExit('Assertions required')
    run(Path(sys.argv[1]),sys.argv[2:] or ['ten','wide','flat'])
