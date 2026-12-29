"""Generated only. In-memory alternatives for encoding 56 live book events with exact bytes."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from encode240 import ROOT, Recorder, make_script, PROBE


def run(output):
    node,why=Recorder.runtime()
    assert node,why
    cmd=Recorder.command(node)
    flags=cmd[1:cmd.index(str(Recorder.SCRIPT))]
    src=(ROOT/'apex/session_evidence.cjs').read_text(encoding='utf8')
    src=src[src.index('function encoder(origin)'):src.index('module.exports=')]
    a="text+=','+JSON.stringify({response,age,state,now}).slice(1);"
    assert a in src
    b="""if(Number.isFinite(response)&&Number.isFinite(age)&&(now===null||Number.isFinite(now))&&typeof state==='string'){
      text+=',"response":'+response+',"age":'+age+',"state":'+JSON.stringify(state)+',"now":'+now+'}';
    }else """+a
    c=b.replace("JSON.stringify(state)","key(state)[0].slice(0,-1)")
    variants=[src,src.replace(a,b),src.replace(a,c)]
    probe=PROBE.replace('const encoders=[require(REFERENCE).encoder,require(path.join(root,files[0])).encoder];',
                        'const encoders='+json.dumps(variants)+'.map(src=>new Function(src+";return encoder;")());')
    probe=probe.replace('functions.push(o=>Buffer.from(JSON.stringify(o)));','')
    probe=probe.replace('for(let k=0;k<3;k++){','''const truth=Buffer.from(JSON.stringify(pack));
    const n=(pack.analysis.books||[]).reduce((sum,b)=>sum+b.pulses.length,0);
    for(let k=0;k<(n>=50?60:3);k++){''').replace('results[v]=value;', "assert.ok(value.equals(truth));results[v]=value;")
    probe=probe.replace('if(i>=480&&i<1176)measured[v].push(ms);','if(n>=50)measured[v].push(ms);')
    with tempfile.TemporaryDirectory(prefix='pulse240-') as td:
        script=Path(td)/'compare.cjs'
        make_script(script,False,True)
        s=script.read_text(encoding='utf8').replace('  const observer=rig(',probe+'\n  const observer=rig(')
        s=s.replace('const out={tradeCheck,','const out={measured,idx,tradeCheck,')
        script.write_text(s,encoding='utf8')
        r=json.loads(subprocess.check_output([node,*flags,str(script),'10','after',str(ROOT),'--inspect236','--later'],cwd=ROOT))
        assert r['idx']==301 and min(len(v) for v in r['measured'])>200
        for v in r['measured']:
            a=sorted(v)
            print(len(a),a[len(a)//2],a[int(.95*len(a))-1],a[-1])
        output.write_text(json.dumps(dict(measured=r['measured'],checks=r['idx'],proof=r['proof']))+'\n',encoding='utf8')


if __name__=='__main__':run(Path(sys.argv[1]))
