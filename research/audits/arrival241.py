"""Generated first-held probes around the real Node state callback. Windows, no tab."""
import json
import sys
from pathlib import Path
from unittest.mock import patch
from paced241 import ROOT, trial, paced236, progress

HOOK=r"""
const lines=require('node:readline'), fs=require('node:fs'), path=require('node:path');
const create=lines.createInterface;
let sink=521;
function reference(){
  const before=process.hrtime.bigint();
  let n=sink;
  for(let j=0;j<16000;j++) n=Math.imul(n,1664525)+1013904223|0;
  sink=n;
  return Number(process.hrtime.bigint()-before)/1000;
}
for(let i=0;i<80;i++)reference();
lines.createInterface=function(...args){
  const input=create.apply(this,args), emit=input.emit, samples=[], extra=[];
  input.emit=function(name,...args){
    const seq=name==='line' && Number(args[0].split('\t',1)[0]);
    if(!seq)return emit.call(this,name,...args);
    const probe=reference();
    const t=process.hrtime.bigint();
    const result=emit.call(this,name,...args);
    samples.push([seq,Number(process.hrtime.bigint()-t)/1e6]);
    extra.push([seq,probe,reference()]);
    return result;
  };
  input.on('close',()=>{
    fs.writeFileSync(path.join(__dirname,'timing.json'),JSON.stringify(samples));
    fs.writeFileSync(path.join(__dirname,'reference.json'),JSON.stringify({sink,extra}));
  });
  return input;
};
"""


def run(base,out):
    measured=paced236.measured
    def collect(folder,root):
        result=measured(folder,root)
        control=json.loads((folder/'reference.json').read_bytes())
        assert [v[0] for v in control['extra']]==list(range(2,99,2))
        return dict(**result,control=control)
    rows=[]
    with patch.object(paced236,"HOOK",HOOK),patch.object(paced236,"measured",collect):
        for i,build in enumerate(['before','after','after','before']):
            progress(i,4,build+' · no tab · around each state callback')
            r=trial(base if build=='before' else ROOT,'no_tab',build=='after')
            print(build,r['handler_ms'][13],r['control']['extra'][13],flush=True)
            rows.append(dict(build=build,**r))
            out.write_text(json.dumps(rows,separators=(',',':'))+'\n',encoding="utf8")
    progress(4,4,"196 ordered updates and control measurements")


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    run(Path(sys.argv[1]).resolve(),Path(sys.argv[2]))
