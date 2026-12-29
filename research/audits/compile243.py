"""First-execution and compilation markers for a generated cold fill. Local temp files only."""
from pathlib import Path
import json
import sys
import subprocess
from tempfile import TemporaryDirectory
from entry243 import Recorder, generated, DAY, BOOKS, dumps_part, ROOT


def observe(base,width):
    node,why=Recorder.runtime()
    assert node,why
    cmd=Recorder.command(node)
    with TemporaryDirectory(prefix='markers243-') as folder:
        d=Path(folder)
        scripts=d/'signals.cjs'
        original=Path(__file__).with_name('entry242.cjs')
        text=original.read_text(encoding='utf8').replace("__dirname",json.dumps(str(original.parent)))
        text=text.replace("    r.pipe.emit('line',line);", """    if(seq===28)entryStarted243();
    r.pipe.emit('line',line);
    if(seq===28)entryEnded243();""")
        text+="\nfunction entryStarted243(){return 1;}\nfunction entryEnded243(){return 1;}\n"
        scripts.write_text(text,encoding='utf8')
        log=d/'details.log'
        packet=d/'input.json'
        packets=[]
        for i in range(14):
            seq,raw,anchor=generated(width,i,4)
            packets.append([seq,dumps_part(json.loads(raw)),anchor.decode() if anchor else None])
        packet.write_text(json.dumps(dict(day=DAY,books=BOOKS,packets=packets)),encoding='utf8')
        args=[node,*cmd[1:cmd.index(str(Recorder.SCRIPT))],'--log-function-events','--no-logfile-per-isolate',
              '--logfile='+str(log),scripts,base,d,packet]
        result=json.loads(subprocess.check_output(args,env=Recorder.observer_env('235'),timeout=20,
                      creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS))
        rows=[s.split(',',7) for s in log.read_text(encoding='utf8',errors='replace').splitlines()
              if s.startswith('function,')]
        stamps=[int(next(r[6] for r in rows if r[1]=='interpreter' and r[7]==n))
                for n in ('entryStarted243','entryEnded243')]
        marks=[(r[1],r[7],float(r[5])) for r in rows if stamps[0]<int(r[6])<stamps[1] and len(r)==8 and r[5]]
        return dict(width=width,markers=marks,proof=result['proof'])


if __name__=='__main__':
    base=Path(sys.argv[1]).resolve()
    out=Path(sys.argv[2])
    results=[observe(root,n) for n in (8,10,150) for root in [base,ROOT]]
    for x in results:
        print(x['width'],len(x['markers']),[m[1] for m in x['markers'] if m[0]=='interpreter' and m[1]][:40])
    out.write_text(json.dumps(results,separators=(',',':'))+'\n',encoding='utf8')
