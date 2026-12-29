"""Compare encoders on identical held snapshots, using only the generated ten-row fixture."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile

from observer239 import ROOT, Recorder, make_script

PROBE=r"""
  const measured=[[],[],[]], sizes=[], indexed=[];
  const encoders=[require(REFERENCE).encoder,require(path.join(root,files[0])).encoder];
  const real=fs.readFileSync;
  fs.readFileSync=function(name,...args){
    const bytes=real.call(this,name,...args);
    if(typeof bytes==='string' && typeof name==='string' && name.endsWith('session_evidence.cjs'))
      return bytes.replace('function encode(pack,sec){','function encode(pack,sec){global.__capture(pack);');
    return bytes;
  };
  let functions=null,idx=0;
  global.__capture=pack=>{
    if(!functions){
      functions=encoders.map(m=>m(global.window.ApexResearch.origin));
      functions.push(o=>Buffer.from(JSON.stringify(o)));
    }
    const i=(pack.health.sequence-2)/2;
    const results=[];
    for(let k=0;k<3;k++){
      const v=(idx+k)%3;
      const t=process.hrtime.bigint(),value=functions[v](pack);
      const ms=Math.round(Number(process.hrtime.bigint()-t)/1000)/1000;
      results[v]=value;
      if(i>=480&&i<1176)measured[v].push(ms);
    }
    assert.ok(results[0].equals(results[2])&&results[1].equals(results[2]),'byte mismatch at '+i);
    if(i>=480&&i<1176)sizes.push(results[2].length);
    if([484,716,720,784,804,1004].includes(i))indexed.push({i,times:measured.map(v=>v.at(-1)),bytes:results[2].length,
      analysis:Object.fromEntries(Object.entries(pack.analysis).map(([k,v])=>[k,Buffer.byteLength(JSON.stringify(v)??'')])),
      bookPulses:pack.analysis.books.map(r=>r.pulses.length),
      levelBytes:pack.analysis.books.map(b=>Buffer.byteLength(JSON.stringify(b))),
      sections:Object.fromEntries(Object.entries(pack).map(([k,v])=>[k,JSON.stringify(v)?.length??0]))});
    idx++;
  };
"""


if __name__=="__main__":
    if not __debug__:raise SystemExit('Assertions required')
    node,reason=Recorder.runtime()
    assert node,reason
    cmd=Recorder.command(node)
    flags=cmd[1:cmd.index(str(Recorder.SCRIPT))]
    before=Path(sys.argv[1]).resolve()
    probe=PROBE.replace('REFERENCE',json.dumps(str(before/'apex/session_evidence.cjs')))
    with tempfile.TemporaryDirectory(prefix='encode240-') as td:
        script=Path(td)/'compare.cjs'
        make_script(script,False,True)
        s=script.read_text(encoding='utf8').replace('  const observer=rig(',probe+'\n  const observer=rig(')
        s=s.replace('const out={tradeCheck,','const out={measured,sizes,indexed,idx,tradeCheck,')
        assert s.count('global.__capture=')==1
        script.write_text(s,encoding='utf8')
        row=json.loads(subprocess.check_output([node,*flags,str(script),'10','after',str(ROOT),'--inspect236','--later'],cwd=ROOT))
        assert row['idx']==301 and all(len(v)==174 for v in row['measured'])
        assert [r['i'] for r in row['indexed']]==[484,716,720,784,804,1004]
        print([(v['i'],v['times'],v['bytes']) for v in row['indexed']])
        Path(sys.argv[2]).write_text(json.dumps(row,separators=(',',':'))+'\n',encoding='utf8')
