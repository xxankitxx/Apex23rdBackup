"""Bounded to this campaign's private jobs. Never adjusts the Windows power plan."""
import os,time,json,sys,psutil,datetime
from pathlib import Path
base=Path(__file__).resolve().parents[3]/'data/replay/batch/doc203'
sys.path.insert(0,str(Path.home()/'.codex/tools/activity'))
import monitor as activity
directory=activity.location(sys.argv[1])
pulse=Path(os.environ['CODEX_ACTIVITY_FILE'])
statefile=base/'recovery.json'
def readstatus():
    return activity.read(statefile)
def record(message):
    with open(base/'power_guard.log','a',encoding='utf8')as f:
        print(datetime.datetime.now().isoformat(timespec='seconds'),message,file=f)
def controls():
    state=readstatus()
    jobs={}
    for key,(pid,day,rid) in state['running'].items():
        try:
            proc=psutil.Process(pid)
            target=str(base/'sessions'/rid/'worker.py')
            if proc.name().lower()=='python.exe' and target in proc.cmdline() and proc.create_time()>=state['start']-1:
                jobs[(pid,proc.create_time())]=proc
        except psutil.Error:pass
    return jobs,bool(state['running'] or state['pending'])
def stop(proc):
    if proc.is_running() and proc.status()!=psutil.STATUS_STOPPED:
        proc.suspend()
        return True
    return False
def resume(proc):
    if proc.is_running() and proc.status()==psutil.STATUS_STOPPED:proc.resume()
def main():
    held={};last=0;previous=None;online_since=None;high=0;unplugged=None
    try:
        while True:
            jobs,work=controls()
            if not work:break
            battery=psutil.sensors_battery()
            online=battery is not None and battery.power_plugged is True
            pct=battery.percent if battery else -1
            if not online:
                online_since=None;unplugged=unplugged or time.monotonic();high=0
            else:
                online_since=online_since or time.monotonic();unplugged=None
            if not held:high=max(high,pct)
            if online and high-pct>=3:high=pct;online_since=time.monotonic()
            safe=online and pct>=10 and time.monotonic()-online_since>=45
            for ident,proc in jobs.items():
                try:
                    if not safe and ident not in held and stop(proc):held[ident]=proc
                    elif safe and ident in held:resume(held.pop(ident))
                except psutil.Error:pass
            for k in list(held):
                if not held[k].is_running():held.pop(k)
            msg=f"{'AC connected' if online else 'AC missing or unknown'} · {pct}% · {len(held)} paused · {len(jobs)} checked"
            if msg!=previous or time.time()-last>=60:
                activity.write(pulse,dict(completed=len(jobs),stage=msg))
                record(msg);last=time.time();previous=msg
            # Never keep Windows awake on battery. If the charger stays disconnected,
            # end only our confirmed paused workers before reaching a critical charge.
            if unplugged and time.monotonic()-unplugged>=120 and pct<=6:
                for proc in held.values():
                    if proc.is_running():proc.terminate()
                record('Ending task-owned processes to preserve battery')
            time.sleep(2)
    finally:
        for proc in held.values():
            try:resume(proc)
            except psutil.Error:pass
        record('Guard ended')
if __name__=='__main__':main()
