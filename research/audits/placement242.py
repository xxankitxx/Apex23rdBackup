"""Compare Windows core-class hints, limited to private generated benchmark children."""
import ctypes as C
from ctypes import wintypes as W
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from observer241 import ROOT,Recorder,make_script,counters,CASES,progress,stats
from qos241 import fn,snapshot,policy

def classes(process):
    length=W.DWORD()
    get=fn('GetSystemCpuSetInformation',W.LPVOID,W.DWORD,W.LPVOID,W.HANDLE,W.DWORD)
    get(None,0,C.byref(length),process,0)
    assert length.value
    buf=C.create_string_buffer(length.value)
    assert get(buf,length,C.byref(length),process,0)
    a=buf.raw
    i=0
    classes={}
    while i<len(a):
        n=int.from_bytes(a[i:i+4],"little")
        assert n>=8 and i+n<=len(a)
        if a[i+4:i+8]==bytes(4) and n>=32 and not (a[i+19]&2):
            assert a[i+12:i+14]==bytes(2)
            classes.setdefault(a[i+18],[]).append(int.from_bytes(a[i+8:i+12],"little"))
        i+=n
    assert len(classes)==2
    return dict(performance=classes[max(classes)],efficient=classes[min(classes)])


def place(p,label):
    h=W.HANDLE(int(p._handle))
    assert policy(p,'auto')['priority']==16384
    groups=classes(h)
    read=fn("GetProcessDefaultCpuSets",W.HANDLE,W.LPVOID,W.DWORD,W.LPVOID)
    write=fn("SetProcessDefaultCpuSets",W.HANDLE,W.LPVOID,W.DWORD)
    length=W.DWORD()
    actual=(W.DWORD*128)()
    assert read(h,actual,128,C.byref(length)) and length.value==0
    if label!='auto':
        ids=groups[label]
        assert write(h,(W.DWORD*len(ids))(*ids),len(ids))
        assert read(h,actual,128,C.byref(length))
        assert sorted(actual[:length.value])==sorted(ids)
    return {k:len(v) for k,v in groups.items()}


def batch(args,order,caption,base,total):
    children=[]
    host=[]
    try:
        for label in order:
            children.append(subprocess.Popen(args,cwd=ROOT,text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS))
        for p,label in zip(children,order,strict=True):
            assert p.stdout.readline().strip()=='ready 0'
            topology=place(p,label)
        output={}
        with counters(host,True):
            for i in range(1201):
                if i==480:begin=[snapshot(p) for p in children]
                if i==1176:end=[snapshot(p) for p in children]
                if i%120==0:progress(base+i,total,caption)
                for delta in range(len(children)):
                    j=(delta+i)%len(children)
                    p=children[j]
                    p.stdin.write("continue\n")
                    p.stdin.flush()
                    line=p.stdout.readline()
                    if i==1200:
                        result=json.loads(line)
                        p.stdin.close()
                        assert p.wait(timeout=10)==0
                        result['cycles']=end[j][0]-begin[j][0]
                        result['cpuMs']=(end[j][1]-begin[j][1])/10000
                        output[order[j]]=result
                    else:assert line.strip()==f"ready {i+1}",line
        return dict(order=order,host=host,topology=topology,workers=output)
    finally:
        for p in children:
            if p.poll() is None:
                p.terminate()
                p.wait(timeout=10)


def run(source,out,cases):
    node,why=Recorder.runtime()
    assert node,why
    cmd=Recorder.command(node)
    ref={t['case']:t for t in json.loads((ROOT/"docs/evidence241/ten1.json").read_bytes())['trials'] if t['variant']=='after'}
    rows=[]
    total=1201*len(cases)*2
    with tempfile.TemporaryDirectory(prefix="cpu242-") as d:
        for case in cases:
            width,later,held=CASES[case]
            path=Path(d)/(case+'.cjs')
            make_script(path,False,held)
            script=path.read_text(encoding='utf8')
            assert script.count("gate && i%24===0")==1
            path.write_text(script.replace("gate && i%24===0","gate"),encoding="utf8")
            args=[node,*cmd[1:cmd.index(str(Recorder.SCRIPT))],str(path),str(width),"before",str(source),
                  '--inspect236','--samples','--matched',*(['--later'] if later else [])]
            for order in (['auto','performance','efficient'],['efficient','performance','auto']):
                row=batch(args,order,case+' · rotate all three CPU choices',len(rows)*1201,total)
                for label,t in row['workers'].items():
                    b=ref[case]
                    assert t['sourceHash']==b['sourceHash'] and t['proof']==b['proof'] and t['tradeCheck']==b['tradeCheck']
                    print(case,label,stats(t['times'][:696]),flush=True)
                rows.append(dict(**row,case=case))
                out.write_text(json.dumps(rows,separators=(',',':'))+'\n',encoding='utf8')
    progress(total,total,'All private test processes exited')


if __name__=="__main__":
    if not __debug__:raise SystemExit("Assertions required")
    run(Path(sys.argv[1]).resolve(),Path(sys.argv[2]),sys.argv[3:] or ['wide','ten'])
