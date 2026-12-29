"""Read-only half-second Windows processor samples. Run from the source root."""
import json,sys,time,threading
from pathlib import Path
from datetime import datetime
sys.path.insert(0, str(Path.cwd()))
from apex import host_perf as hp
def observe():
    more = {'pp0_mw':r'\Energy Meter(RAPL_Package0_PP0)\Power',
            'pp1_mw':r'\Energy Meter(RAPL_Package0_PP1)\Power'}
    for k,v in [('dpc_pct','% DPC Time'),('interrupt_pct','% Interrupt Time'),('interrupts_s','Interrupts/sec'),
                ('idle_breaks_s','Idle Break Events/sec'),('priv_pct','% Privileged Time'),('user_pct','% User Time'),
                ('c3_pct','% C3 Time'),('clock_interrupts_s','Clock Interrupts/sec')]:
        more[k]=r'\Processor Information(_Total)'+'\\'+v
    old=hp._PATHS
    rows=[]
    try:
        hp._PATHS={**old, **more}
        with hp._counters(threading.Event()) as read:
            for i in range(12):
                time.sleep(.5)
                r={k:round(v,3) if type(v)==float else v for k,v in read().items()}
                rows.append(dict(sample=datetime.now().astimezone().isoformat(),ac=hp._power(),**r))
    finally:
        hp._PATHS=old
    return rows
if __name__=='__main__':
    data=observe()
    Path(sys.argv[1]).write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
    for r in data:print([r[k] for k in ('actual_mhz','package0_mw','pp0_mw','pp1_mw','dpc_pct','interrupt_pct','busy_pct','idle_breaks_s')])
