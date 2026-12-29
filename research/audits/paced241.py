"""Doc 241. Isolated generated latest-state commits at 4 Hz. No market or app."""
import json
import sys
import tempfile
import threading
import time
import uuid
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from paced240 import read_recorder, read_gateway, ROOT, progress, stats, paced236, paced239, pipe, re
from apex.publication import LiveStateBlob, CommitWait
from apex.table import StateBlob, dumps_part


def trial(root,case,updated,preview=False):
    cls=read_recorder(root)
    gateway=read_gateway(root)
    width={"size":8,"eight":8,"ten":10,"wide":150,"no_tab":10}[case]
    generate=paced239.generate if case=="size" else pipe.generated
    tx,tab_reads,seen,publish,scheduled,commits,received=[],[],[],[],[],[],[]
    name="isolated241"+uuid.uuid4().hex
    writer=(LiveStateBlob if updated else StateBlob)(name=name,create=True)
    ready=CommitWait(name) if updated else threading.Event()
    source=StateBlob(name=name)
    screen=StateBlob(name=name)
    if updated:
        assert writer._wake is not None and ready._handle is not None
        if preview:
            import _winapi
            def yielding(h):
                _winapi.SetEvent(h)
                return True
            writer._signal=yielding
    def exercise(r,proc,batch,waits):
        r._ready=ready
        extra=SimpleNamespace(helper=None,pending=None,next_check=float('inf'))
        data=[json.loads(pkt[1]) for pkt in batch]
        if case=="size":
            for obj in data:
                obj["pad"]+="."*(paced239.SIZE-len(dumps_part(obj).encode()))
        encoded=[dumps_part(obj).encode() for obj in data]
        if case=="size":assert all(len(b)==paced239.SIZE for b in encoded)
        send=r._send
        def measure(proc,seq,payload,anchor):
            at=time.perf_counter()
            i=seq//2-1
            assert i==len(received) and payload==encoded[i]
            received.append(at)
            scheduled.append(round((at-start-i*.25)*1000,4))
            send(proc,seq,payload,anchor)
            waits.append(round((time.perf_counter()-at)*1000,4))
        def read():
            if time.perf_counter()>start+16:
                raise TimeoutError("generated input deadline exceeded")
            seq,b=source.read()
            if b:
                extra.pending=batch[seq//2-1][2]
                if seq==98:r.done.set()
            return seq,b
        def dashboard_read():
            seq,b=screen.read()
            if b:seen.append(seq)
            return seq,b
        env=dict(B=SimpleNamespace(read=dashboard_read),OBSERVER=r,LAST_STATE=b"{}",LAST_OK=None,re=re)
        exec(gateway,env)
        def tab():
            while not stop.wait(.05):
                at=time.perf_counter()
                env["latest_state"]()
                tab_reads.append(round(1000*(time.perf_counter()-at),4))
        def commit():
            for i,obj in enumerate(data):
                if stop.wait(max(0,start+i*.25-time.perf_counter())):return
                t=time.perf_counter()
                writer.write_state(obj)
                end=time.perf_counter()
                commits.append(end)
                publish.append(round((end-t)*1000,4))
        stop=threading.Event()
        threads=[threading.Thread(target=commit)]
        if case!="no_tab":threads.append(threading.Thread(target=tab))
        with patch.object(r,"_send",measure),patch.object(r,"_offer",lambda data: None):
            start=time.perf_counter()+.23
            for thread in threads:thread.start()
            try:r._poll_while_running(proc,SimpleNamespace(read=read),extra)
            finally:
                stop.set()
                for thread in threads:thread.join()
        # A native wake can run before the writer returns. Preserve negative
        # deltas explicitly, and also measure from scheduled availability.
        tx.extend(round((a-b)*1000,4) for a,b in zip(received,commits,strict=True))
    try:
        with tempfile.TemporaryDirectory(prefix='pipe241-') as d:
            with patch.object(pipe,"Recorder",cls),patch.object(paced236,"Recorder",cls), \
                 patch.object(pipe,"generated",generate),patch.object(pipe,"polled",exercise), \
                 patch.object(paced236,"trial",lambda directory,unused,poll:pipe.trial(directory,width,poll)):
                result=paced236.measured(Path(d),root)
        assert len(tx)==49 and min(scheduled)>=0 and len(publish)==49
        assert len(seen)>=40 if case!="no_tab" else not seen
        return dict(**result,case=case,ready=updated,toSendMs=scheduled,afterReturnMs=tx,
                    writeMs=publish,distinctTabStates=len(seen),localTabReadMs=stats(tab_reads) if tab_reads else None)
    finally:
        if updated:ready.close()
        source.close()
        screen.close()
        writer.close()
        writer.unlink()


if __name__=="__main__":
    if not __debug__:raise SystemExit("Assertions required")
    baseline=Path(sys.argv[1]).resolve()
    output=Path(sys.argv[2])
    preview="--preview" in sys.argv[3:]
    cases=[c for c in sys.argv[3:] if c!="--preview"] or ["ten","size","eight","wide","no_tab"]
    rows=[]
    total=4*len(cases)
    for case in cases:
        for v in ("before","after","after","before"):
            progress(len(rows),total,case+" · "+v+" · private shared memory, real worker")
            r=trial(baseline if v=="before" else ROOT,case,v=="after",preview)
            rows.append(dict(build=v,**r))
            print(case,v,stats(r["toSendMs"][13:33]),stats(r["handler_ms"][13:33]),flush=True)
            output.write_text(json.dumps(rows,separators=(",",":"))+"\n",encoding="utf8")
    progress(total,total,str(total*49)+" ordered updates · 8 account clocks per run")
