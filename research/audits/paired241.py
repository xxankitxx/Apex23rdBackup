"""Same generated fixture. Switch the running child every update at observer priority."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from observer241 import ROOT, Recorder, progress, make_script, stats, counters, FIELDS, CASES
from qos241 import snapshot,policy


def compare(commands,caption,base,total):
    children=[]
    measures=[]
    try:
        for cmd in commands:
            children.append(subprocess.Popen(cmd,cwd=ROOT,text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS))
        for p in children:
            assert p.stdout.readline().strip()=="ready 0"
            assert policy(p,"auto")["priority"]==16384
        reports=[None,None]
        # Alternate the first mover for successive full snapshots.
        # Swap its order for intermediate calls too. Swap the two variants next run.
        first=None
        with counters(measures,True):
            for i in range(1201):
                if i==480:first=[snapshot(p) for p in children]
                if i==1176:last=[snapshot(p) for p in children]
                if i%120==0:progress(base+i,total,caption)
                for j in ([0,1] if (i+i//4)%2==0 else [1,0]):
                    p=children[j]
                    p.stdin.write("continue\n")
                    p.stdin.flush()
                    line=p.stdout.readline()
                    if i==1200:
                        t=reports[j]=json.loads(line)
                        p.stdin.close()
                        assert p.wait(timeout=10)==0
                        t["cycles"]=last[j][0]-first[j][0]
                        t["cpuMs"]=(last[j][1]-first[j][1])/10000
                    else:
                        assert line.strip()==f"ready {i+1}",line
        return reports,measures
    finally:
        for p in children:
            if p.poll() is None:
                p.terminate()
                p.wait(timeout=10)


def run(original,out,cases):
    node,why=Recorder.runtime()
    assert node,why
    cmd=Recorder.command(node)
    ref={x['case']:x for x in json.loads((ROOT/'docs/evidence240/ten1.json').read_bytes())['trials'] if x['variant']=='after'}
    total=len(cases)*2*1201
    runs=[]
    with tempfile.TemporaryDirectory(prefix="paired241-") as d:
        for case in cases:
            width,later,held=CASES[case]
            pat=Path(d)/(case+".cjs")
            make_script(pat,False,held)
            s=pat.read_text(encoding="utf8")
            assert s.count("gate && i%24===0")==1
            pat.write_text(s.replace("gate && i%24===0","gate"),encoding="utf8")
            def command(label):
                build=ROOT if label=="after" else original
                return [node,*cmd[1:cmd.index(str(Recorder.SCRIPT))],str(pat),str(width),label,str(build),
                        "--inspect236","--samples","--matched",*(["--later"] if later else [])]
            for order in (["before","after"],["after","before"]):
                ts,measures=compare([command(v) for v in order],case+" · "+" / ".join(order),len(runs)*1201,total)
                for v,t in zip(order,ts,strict=True):
                    assert t['variant']==v and ref[case]['tradeCheck']==t['tradeCheck']
                    if v=="before":assert ref[case]['proof']==t['proof']
                    for key in FIELDS:assert t['proof'][key]==ref[case]['proof'][key]
                    print(case,v,stats(t['times'][:696 if held else 721]),flush=True)
                runs.append(dict(case=case,trials=ts,samples=measures))
                out.write_text(json.dumps(runs,separators=(',',':'))+'\n',encoding='utf8')
    progress(total,total,"Generated publication pairs checked")


if __name__=='__main__':
    if not __debug__:raise SystemExit("Enable assertions")
    run(Path(sys.argv[1]).resolve(),Path(sys.argv[2]),sys.argv[3:] or ["ten","wide","flat","held"])
