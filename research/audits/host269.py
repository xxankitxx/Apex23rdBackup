"""Capture host counters while a generated-input benchmark runs. No live files."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from threading import Event
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from apex import host_perf

def now():
    return round(time.perf_counter_ns()/1e6, 3)

def process_clock():
    """Optional CPU time of our own task's activity panel, no process discovery."""
    identity=os.environ.get("AUDIT269_MONITOR")
    if not identity:
        return lambda: None
    import psutil
    pid,started=identity.split(",")
    proc=psutil.Process(int(pid))
    if abs(proc.create_time()-float(started))>.01:
        raise RuntimeError("The requested task monitor has exited")
    def read():
        try:
            t=proc.cpu_times()
            return (t.user+t.system)*1e3
        except psutil.Error:
            return None
    return read


def main():
    name, cmd = sys.argv[1], sys.argv[2:]
    assert re.fullmatch(r"[a-zA-Z0-9_-]+",name)
    if name in ('alt2Control','image5Control'):
        assert cmd[:2]==['node','tests/twins269.cjs'] and cmd[3]==name
    else:
        assert cmd[0]=='node' and any(Path(x).name in ('bench269.cjs','pressure268.cjs','startup268.cjs','pipe268.cjs','isolate268.cjs','alternate268.cjs') for x in cmd)
    out=ROOT/'docs'/'evidence269'/('host-'+name+'.json')
    out.parent.mkdir(parents=True,exist_ok=True)
    assert not out.exists()
    samples=[]
    panel=process_clock()
    with host_perf._counters(Event()) as read:
        last=panel()
        t0=now()
        with subprocess.Popen(cmd, cwd=ROOT,creationflags=subprocess.CREATE_NO_WINDOW) as p:
            try:
                while True:
                    try:
                        p.wait(timeout=.1)
                    except subprocess.TimeoutExpired:
                        pass
                    row=read()
                    current=panel()
                    if current is not None and last is not None:
                        row['monitor_cpu_ms']=current-last
                    last=current
                    end=now()
                    samples.append(dict(start=t0,end=end,power=host_perf._power(),**{
                        k:round(v,3) if v is not None else None for k,v in row.items()}))
                    t0=end
                    if p.poll() is not None:
                        break
            finally:
                if p.poll() is None:
                    p.terminate()
                    p.wait()
    with out.open("x",encoding="utf8") as fp:
        json.dump(dict(status=p.returncode,rows=samples),fp,separators=(',',':'))
    freq=[x['actual_mhz'] for x in samples if x['actual_mhz'] is not None]
    print(name,len(samples),'counter samples, actual MHz',min(freq,default=None),max(freq,default=None))
    raise SystemExit(p.returncode)

if __name__=='__main__':
    main()
