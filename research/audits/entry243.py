"""Fresh, below-normal generated worker comparisons. No historical or market data."""
import json
from pathlib import Path
from statistics import median
import subprocess
import sys
import tempfile
import time
from compare242 import retry_progress
retry_progress()
from observer_pipe235 import generated, ROOT, Recorder, DAY, BOOKS
from observer241 import counters,progress
from apex.table import dumps_part

FLAGS={'normal':[], 'one':['--v8-pool-size=1'], 'simple':['--max-opt=1'],
       'noMaglev':['--no-maglev'], 'two':['--v8-pool-size=2']}


def instrument(path):
    # Run the archived test body verbatim except for additional measurements.
    # The two control computations and CPU calls are outside the reported interval.
    s=Path(__file__).with_name("entry242.cjs").read_text(encoding='utf8')
    def edit(a,b):
        nonlocal s
        assert s.count(a)==1,a
        s=s.replace(a,b)
    edit("path.join(__dirname,'observer_trace235.cjs')",json.dumps(str(Path(__file__).with_name("observer_trace235.cjs").resolve())))
    edit('let last,elapsed;',"""
let last,elapsed,sink=17;
const thread=()=>process.threadCpuUsage?.()||{system:0,user:0};
function fixed(){
  const a=performance.now();
  let x=sink;
  for(let j=0;j<16000;j++)x=Math.imul(x,1664525)+1013904223|0;
  sink=x;
  return Math.round((performance.now()-a)*10000)/10;
}
for(let i=0;i<80;i++)fixed();
const dataPoints=[];
const delta=(a,b)=>(a.system+a.user-b.system-b.user)/1000;
""")
    edit('    const line=seq+',"""    const pre=fixed(),cpu=process.cpuUsage(),own=thread();
    const line=seq+""")
    edit('    if(seq===28){\n      elapsed=performance.now()-begin;',"""    elapsed=performance.now()-begin;
    const post=fixed(),self=thread(),used=process.cpuUsage();
    dataPoints.push({seq,ms:+elapsed.toFixed(4),pre,post,selfMs:delta(self,own),cpuMs:delta(used,cpu)});
    if(seq===28){""")
    edit('JSON.stringify({elapsed:compact(elapsed)','JSON.stringify({dataPoints,sink,elapsed:compact(elapsed)')
    path.write_text(s,encoding='utf8')


def run(base,out,count,modes,measure):
    node,why=Recorder.runtime()
    assert node,why
    cmd=Recorder.command(node)
    default=cmd[1:cmd.index(str(Recorder.SCRIPT))]
    old=[k for k in default if k.startswith('--max-') and 'space' in k]
    assert len(old)==2
    # Fresh process for every observation. Mirror order and rotate which
    # configuration sees each position in the sequence.
    rows=[]
    total=count*len(modes)*3
    expected={t['width']:t['proof'] for t in json.loads((ROOT/'docs/evidence242/entry.json').read_bytes()) if t['build']=='after'}
    with tempfile.TemporaryDirectory(prefix='entry243-') as folder:
        temp=Path(folder)
        script=Path(__file__).with_name('entry242.cjs')
        if measure:
            script=temp/'stage.cjs'
            instrument(script)
        for width in [10,150,8]:
            src=temp/'generated.json'
            packets=[]
            for i in range(14):
                seq,raw,anchor=generated(width,i,4)
                packets.append([seq,dumps_part(json.loads(raw)),anchor.decode() if anchor else None])
            src.write_text(json.dumps(dict(day=DAY,books=BOOKS,packets=packets)),encoding='utf8')
            host=[]
            with counters(host, True):
                for i in range(count):
                    k=i//2%len(modes)
                    order=modes[k:]+modes[:k] if len(modes)>2 else modes
                    for v in order[::-1 if i%2 else 1]:
                        progress(len(rows),total,f'{width} rows · cold fill · {v}')
                        root=ROOT if v=='after' else base
                        flags=default if v=='after' else old+FLAGS.get(v,[])
                        with tempfile.TemporaryDirectory(dir=folder) as disk:
                            args=[node,*flags,script,root,disk,src]
                            start=time.perf_counter()
                            r=json.loads(subprocess.check_output(args,env=Recorder.observer_env('235'),
                                creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS,timeout=30))
                            ms=round((time.perf_counter()-start)*1000,3)
                        assert r['proof']==expected[width],r['proof']
                        assert 'first held ' in r['report'] and 'peak seq 28 ' in r['report']
                        if measure:
                            assert [x['seq'] for x in r['dataPoints']]==list(range(2,29,2))
                            assert r['elapsed']==r['dataPoints'][-1]['ms']
                        rows.append(dict(width=width,build=v,flags=flags,startToExitMs=ms,wall_ms=time.time_ns()//1000000,**r))
            rows[-1]['host']=host
            out.write_text(json.dumps(rows,separators=(',',':'))+'\n',encoding='utf8')
            for v in modes:
                a=[t['elapsed'] for t in rows if t['build']==v and t['width']==width]
                print(width,v,len(a),median(a),max(a),flush=True)
    progress(total,total,'All generated cold accounts and receipts matched Doc 242')


if __name__=='__main__':
    if not __debug__:raise SystemExit('Assertions required')
    modes=[s for s in sys.argv[4:] if s!='--control'] or ['before','after']
    assert all(m in [*FLAGS,'before','after'] for m in modes)
    run(Path(sys.argv[1]).resolve(),Path(sys.argv[2]),int(sys.argv[3]),modes,'--control' in sys.argv)
