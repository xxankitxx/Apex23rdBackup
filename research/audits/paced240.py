"""Doc 240. Actual observer poller and stdin, local generated publications and mock tab.
Use the previous and current gateway state reader. No engine, account or live file access.
"""
import ast
import importlib.util
import json
from pathlib import Path
import re
import sys
import tempfile
import threading
import time
from types import SimpleNamespace
from unittest.mock import patch

from observer_pairs235 import ROOT, progress, stats
import observer_pipe235 as pipe
import paced236
import paced239


def read_recorder(folder):
    spec=importlib.util.spec_from_file_location("apex._isolated",folder/"apex/evidence_recorder.py")
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.Recorder


def read_gateway(folder):
    # Isolate the state reader, without starting an ASGI app, opening a
    # port, or loading the real gateway's shared table.
    tree=ast.parse((folder/"apex/gateway.py").read_text(encoding="utf-8-sig"))
    tree.body=[node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name=="latest_state"
               or isinstance(node,ast.Assign) and getattr(node.targets[0],"id",None)=="_OK_RE"]
    return compile(tree,"isolated_gateway.py","exec")


def trial(folder,case):
    recorder=read_recorder(folder)
    gateway=read_gateway(folder)
    width={"size":8,"eight":8,"ten":10,"wide":150,"no_tab":10}[case]
    generate=paced239.generate if case=="size" else pipe.generated
    tx=[]
    hints=[]
    durations=[]
    ready=hasattr(recorder,"notify_state")

    def exercise(r,proc,batch,waits):
        if ready:
            r._ready=threading.Event()  # as in start(), without real pipe supervisor
        send=r._send
        def measure(proc,seq,payload,extra):
            tx.append(round((time.perf_counter()-start)*1000-(seq//2-1)*250,3))
            send(proc,seq,payload,extra)
        # A second reader sees only the latest publication. No generated
        # message can be inserted into the recorder from this caller.
        previous=-1
        def read():
            nonlocal previous
            i=min(48,int((time.perf_counter()-start)*4//1))
            if i<=previous:return 0,None
            previous=i
            hints.append(i)
            return batch[i][:2]
        env=dict(B=SimpleNamespace(read=read),OBSERVER=r,LAST_STATE=b"{}",LAST_OK=None,re=re)
        exec(gateway,env)
        quit_tab=threading.Event()
        def tab():
            while not quit_tab.wait(.05):
                at=time.perf_counter()
                env["latest_state"]()
                durations.append(round(1000*(time.perf_counter()-at),4))
        thread=threading.Thread(target=tab,name="isolated-generated-state")
        with patch.object(r,"_send",measure):
            start=time.perf_counter()+r.POLL_S
            if case!="no_tab":thread.start()
            try:
                pipe_poll(r,proc,batch,waits)
            finally:
                quit_tab.set()
                if thread.ident is not None:thread.join()
    pipe_poll=pipe.polled
    with tempfile.TemporaryDirectory(prefix="pipe240-") as d:
        with patch.object(pipe,"Recorder",recorder),patch.object(paced236,"Recorder",recorder), \
             patch.object(pipe,"generated",generate),patch.object(pipe,"polled",exercise), \
             patch.object(paced236,"trial",lambda directory,unused,poll:pipe.trial(directory,width,poll)):
            result=paced236.measured(Path(d),folder)
        assert len(tx)==49 and min(tx)>=0
        assert len(hints)>=40 if case!="no_tab" else not hints
        return dict(**result,case=case,ready=ready,toSendMs=tx,distinctTabStates=len(hints),
                    localTabReadMs=stats(durations) if durations else None)


if __name__=="__main__":
    if not __debug__:raise SystemExit("Assertions required")
    baseline=Path(sys.argv[1]).resolve()
    output=Path(sys.argv[2])
    cases=sys.argv[3:] or ["ten","size","eight","wide","no_tab"]
    rows=[]
    total=4*len(cases)
    for case in cases:
        for v in ("before","after","after","before"):
            progress(len(rows),total,case+" · "+v+" · independent reader and poller")
            r=trial(baseline if v=="before" else ROOT,case)
            assert r["ready"]==(v=="after")
            rows.append(dict(build=v,**r))
            print(case,v,stats(r["toSendMs"][13:33]),stats(r["handler_ms"][13:33]),flush=True)
            output.write_text(json.dumps(rows,separators=(",",":"))+"\n",encoding="utf8")
    progress(total,total,str(total*49)+" ordered updates · 8 account clocks per run")
