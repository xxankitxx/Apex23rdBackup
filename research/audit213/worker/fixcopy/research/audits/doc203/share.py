"""Doc 203. Bounded per-run progress relay for already started Windows workers.
Share read, write AND delete. Close the handle before updating a separate monitor input.
"""
import os,json,time,sys,ctypes,msvcrt
from pathlib import Path
from ctypes import wintypes as w
kernel=ctypes.WinDLL("kernel32",use_last_error=True)
create=kernel.CreateFileW
create.argtypes=w.LPCWSTR,w.DWORD,w.DWORD,w.LPVOID,w.DWORD,w.DWORD,w.HANDLE
create.restype=w.HANDLE
def load(p):
    handle=create(str(p),0x80000000,7,None,3,0x80,None)
    if handle==ctypes.c_void_p(-1).value:return None
    try:
        fd=msvcrt.open_osfhandle(handle,os.O_RDONLY|os.O_BINARY)
    except Exception:
        kernel.CloseHandle(w.HANDLE(handle)); raise
    try:
        with os.fdopen(fd,'rb')as f:return json.loads(f.read())
    except (OSError,ValueError):return None
def main():
    sys.path.insert(0,str(Path.home()/'.codex/tools/activity'))
    import monitor as m
    b=Path(__file__).resolve().parents[3]/'data/replay/batch/doc203'
    folder=m.location(sys.argv[1]);limit=load(b/'campaign.json')['deadline']
    stamp={};mirrors={}
    own=Path(os.environ['CODEX_ACTIVITY_FILE'])
    while time.time()<limit+135:
        state=load(b/'status.json')
        if not state:time.sleep(2);continue
        active=[*state['running'],'framesA203','framesB203','primary203','conditional203','health203']
        for key in active:
            item=load(folder/('item-'+key+'.json'))
            if not item or item['status'] in m.FINAL:continue
            path=m.progress_file(folder,key)
            try:t=path.stat().st_mtime_ns
            except OSError:continue
            if stamp.get(key)==t:continue
            obj=load(path)
            if not obj:continue
            mirror='shared_'+key
            if item['id']==key:
                # Keep the registered PID, job file, stage, status and updates from the owning process.
                # Only the sampler's progress lookup changes for this run. No installed files edited.
                m.register(folder,key,id=mirror)
            elif item['id']!=mirror:continue
            try:m.write(m.progress_file(folder,mirror),obj)
            except PermissionError:continue
            stamp[key]=t;mirrors[key]=mirror
        m.write(own,dict(completed=len(stamp),stage=f'Windows shared reads · {len(stamp)} progress streams protected'))
        if (b/'stop').exists() and not state['running']:break
        time.sleep(4)
    for k,alias in mirrors.items():
        i=load(folder/('item-'+k+'.json'))
        if i and i['id']==alias and i['status'] in m.FINAL:m.register(folder,k,id=k)
    print('Closed task-scoped shared-read progress relay')
if __name__=='__main__':main()
