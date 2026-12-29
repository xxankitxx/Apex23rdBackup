"""Short CPU-only control. No engine, files in the timed loop, network or Node."""
from pathlib import Path
import json
import sys
import threading
import time
import zlib
import psutil
from compare242 import retry_progress
retry_progress()
from observer_pairs235 import progress,ROOT
sys.path.insert(0,str(ROOT))
from apex import host_perf


def collect():
    m=psutil.Process()
    m.nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    buf=bytes(range(256))*4096
    rows=[]
    steps=[0,1,2,0,2,1,0]
    with host_perf._counters(threading.Event()) as read:
        for count in steps:
            done=threading.Event()
            counts=[0]*count
            def worker(i):
                while not done.is_set():
                    # Independent one-MiB CRC computations on in-memory data.
                    zlib.crc32(buf)
                    counts[i]+=1
            threads=[threading.Thread(target=worker,args=(i,)) for i in range(count)]
            for t in threads:t.start()
            try:
                progress(len(rows),6*len(steps),str(count)+" background compute threads in one test process")
                read()
                for j in range(6):
                    start=time.perf_counter()
                    cpu=time.process_time()
                    base=counts.copy()
                    time.sleep(1)
                    sample=read()
                    finish=time.perf_counter()
                    work=[b-a for a,b in zip(base,counts)]
                    cpu=time.process_time()-cpu
                    with_probe=time.perf_counter()
                    for _ in range(12):
                        zlib.crc32(buf)
                    wall=time.perf_counter()-with_probe
                    rows.append(dict(threads=count,step=j,seconds=finish-start,work=work,
                                     process_s=cpu,probe_ms=1000*wall,ac=host_perf._power(),**sample))
            finally:
                done.set()
                for t in threads:t.join()
    progress(len(rows),len(rows),"All private compute threads joined")
    return rows


if __name__=='__main__':
    a=collect()
    Path(sys.argv[1]).write_text(json.dumps(a,indent=2)+"\n",encoding="utf8")
    for n in [0,1,2]:
        from statistics import median
        print(n,[round(median(t[k] for t in a if t["threads"]==n),3)
                 for k in ("actual_mhz","package0_mw","busy_pct","probe_ms")])
