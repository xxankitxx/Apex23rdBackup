"""Read-only, local Windows host check. No market data or active app required."""
import ctypes as C, ctypes.wintypes as W, subprocess, threading, json, time, sys
from pathlib import Path
from collections import defaultdict
from datetime import datetime
import psutil
sys.path.insert(0, str(Path.cwd()))
from apex import host_perf as hp
k=C.WinDLL("kernel32",use_last_error=True)
def api(name,*args,ret=W.BOOL):
    f=getattr(k,name); f.argtypes=args; f.restype=ret; return f
def qos(pid):
    op=api('OpenProcess',W.DWORD,W.BOOL,W.DWORD,ret=W.HANDLE)
    close=api('CloseHandle',W.HANDLE)
    info=api('GetProcessInformation',W.HANDLE,C.c_int,W.LPVOID,W.DWORD)
    h=op(0x1000,False,pid)
    if not h: return {'error':C.get_last_error()}
    try:
        st=(W.DWORD*3)(1,0,0)
        out={'priority':psutil.Process(pid).nice().name}
        if not info(h,4,C.byref(st),C.sizeof(st)):
            out['error']=C.get_last_error()
        else:
            out.update(control=st[1],state=st[2],execution='auto' if not st[1]&1 else 'EcoQoS' if st[2]&1 else 'HighQoS')
        return out
    finally: close(h)
def cpu_topology():
    info=api('GetSystemCpuSetInformation',W.LPVOID,W.DWORD,C.POINTER(W.DWORD),W.HANDLE,W.DWORD)
    length=W.DWORD(); info(None,0,C.byref(length),None,0)
    if not length.value: return []
    buf=C.create_string_buffer(length.value)
    if not info(buf,length.value,C.byref(length),None,0): return []
    block=buf.raw; i=0; out=[]
    while i+32<=len(block):
        size=int.from_bytes(block[i:i+4],'little')
        if size<32:break
        if block[i+4:i+8]==b'\0'*4:
            out.append({'instance':f"{int.from_bytes(block[i+12:i+14],'little')},{block[i+14]}",'core':block[i+15],'class':block[i+18]})
        i+=size
    return out
def proc_census():
    out={}
    for p in psutil.process_iter(['cpu_times','name','create_time'],ad_value=None):
        t=p.info['cpu_times']
        if p.pid==0 or not t:continue
        app=(p.info['name'] or '').lower().split('.')[0]
        if app in ('chrome','msedge','msedgewebview2','firefox'): cat='browser'
        elif app in ('powershell','pwsh','conhost','windowsterminal','cmd'): cat='terminal'
        elif app.startswith(('python','node','codex','chatgpt')):cat=app.split('-')[0]
        elif app in ('system','registry','svchost','dwm','explorer','services'):cat='windows'
        else:cat='others'
        out[p.pid,p.info['create_time']]=(cat,t.user+t.system)
    return out
def check():
    out={'time':datetime.now().astimezone().isoformat(),'cores':cpu_topology(),'processes':{'python':qos(psutil.Process().pid)},'samples':[]}
    for label,flags in [('node_default',0),('node_observer',subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)]:
        with subprocess.Popen(['node','-e','console.log("ready");process.stdin.resume()'],creationflags=flags,stdout=subprocess.PIPE,stdin=subprocess.PIPE) as proc:
            assert proc.stdout.readline().strip()==b'ready'
            out['processes'][label]=qos(proc.pid)
            proc.communicate(timeout=3)
            assert proc.returncode==0
    for core in out['cores']:
        instance=core['instance']
        for name in ('actual_mhz','busy_pct','limit_pct','limit_flags','requested_mhz'):
            hp._PATHS[instance+':'+name]=hp._PATHS[name].replace('_Total',instance)
        hp._PATHS[instance+':parked']=rf'\Processor Information({instance})\Parking Status'
    with hp._counters(threading.Event()) as read:
        prev=proc_census();start=time.monotonic()
        for _ in range(5):
            time.sleep(1)
            sample=read();curr=proc_census();now=time.monotonic()
            groups=defaultdict(float)
            for pid,(cat,val) in curr.items():
                if pid in prev:groups[cat]+=100*(val-prev[pid][1])/((now-start)*psutil.cpu_count())
            sample.update(interval=now-start,ac=hp._power())
            sample={k:round(v,3) if isinstance(v,float) else v for k,v in sample.items()}
            sample['cpu_share_pct']={k:round(v,3) for k,v in sorted(groups.items()) if v>0}
            out['samples'].append(sample);start=now;prev=curr
    return out
if __name__=='__main__':
    result=check();Path(sys.argv[1]).write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(result['processes']);print(result['cores'])
    for row in result['samples']:
        print('MHz',row['actual_mhz'],'Busy',row['busy_pct'],'Power',row['package0_mw'],'Queue',row['queue'],'per core',[row[c['instance']+':actual_mhz'] for c in result['cores']])
        print(row['cpu_share_pct'])

