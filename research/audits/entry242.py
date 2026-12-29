"""Generated cold-fill diagnostics. Private fresh process and files for each fill."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from observer_pipe235 import generated, ROOT, Recorder, DAY, BOOKS
from compare242 import retry_progress
retry_progress()
from observer_pairs235 import progress
import time
from apex.table import dumps_part


def run(old,out,loops,eager=False):
    node,why=Recorder.runtime()
    assert node,why
    cmd=Recorder.command(node)
    script=Path(__file__).with_suffix('.cjs')
    rows=[]
    for width in [10,150,8]:
        baseline=None
        with tempfile.TemporaryDirectory(prefix='entry242-') as folder:
            src=Path(folder)/'generated.json'
            packets=[]
            for i in range(14):
                seq,raw,anchor=generated(width,i,4)
                packets.append([seq,dumps_part(json.loads(raw)),anchor.decode() if anchor else None])
            src.write_text(json.dumps(dict(day=DAY,books=BOOKS,packets=packets)),encoding='utf8')
            for i,v in enumerate(['before','after','after','before']*loops):
                progress(len(rows),12*loops,f"{width} rows · fresh entry · {v}")
                root=old if v=='before' and not eager else ROOT
                extra=['--no-lazy'] if eager and v=='after' else []
                with tempfile.TemporaryDirectory(dir=folder) as disk:
                    args=[node,*cmd[1:cmd.index(str(Recorder.SCRIPT))],*extra,script,root,disk,src]
                    start=time.perf_counter()
                    r=json.loads(subprocess.check_output(args,env=Recorder.observer_env('235'),
                        creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS))
                    r['startToExitMs']=round((time.perf_counter()-start)*1000,3)
                    r['options']=extra
                if baseline is None:baseline=r['proof']
                assert r['proof']==baseline,(r['proof'],baseline)
                if v=='after':assert 'first held ' in r['report'] and 'peak seq 28 ' in r['report']
                rows.append(dict(width=width,build=v,**r))
                out.write_text(json.dumps(rows,separators=(',',':'))+'\n',encoding='utf8')
                print(width,v,r['elapsed'],flush=True)
    progress(len(rows),len(rows),'Verified first-held accounting, snapshot and journal digests')


if __name__=="__main__":
    if not __debug__:raise SystemExit("Assertions required")
    run(Path(sys.argv[1]).resolve(),Path(sys.argv[2]),int(sys.argv[3]) if len(sys.argv)>3 else 4,'--eager' in sys.argv)
