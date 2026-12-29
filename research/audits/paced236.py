"""Paced, isolated 8-option ABBA. No application startup, history or market feed."""
from pathlib import Path
import json
import sys
import tempfile
from unittest.mock import patch
from observer_pipe235 import Recorder, config, trial, ROOT
from observer_pairs235 import stats, progress

# Include the verified listener and its synchronous work. Write one small
# result only after input closes. Exclude the separate anchors packet.
HOOK = r"""
const lines=require('node:readline'), fs=require('node:fs'), path=require('node:path');
const create=lines.createInterface;
lines.createInterface=function(...args){
  const input=create.apply(this,args), emit=input.emit, samples=[];
  input.emit=function(name, ...values){
    const seq=name==='line' && Number(values[0].split('\t',1)[0]);
    if(!seq)return emit.call(this,name,...values);
    const t=process.hrtime.bigint();
    const result=emit.call(this,name,...values);
    samples.push([seq,Number(process.hrtime.bigint()-t)/1e6]);
    return result;
  };
  input.on('close',()=>fs.writeFileSync(path.join(__dirname,'timing.json'),JSON.stringify(samples)));
  return input;
};
"""


def measured(folder, root):
    hook=folder/'hook.cjs'
    hook.write_text(HOOK,encoding='ascii')
    command=Recorder.command
    def inject(node):
        argv=command(node)
        argv[1:1]=['--require',str(hook)]
        return argv

    with patch.object(config,'DATA_DIR',str(folder)), patch.object(config,'STATIC_DIR',str(folder/'static')), \
         patch.object(config,'PORT',42006), patch.object(Recorder,'SCRIPT',root/'apex/session_evidence.cjs'), \
         patch.object(Recorder,'command',inject):
        result=trial(folder,8,True)
    rows=json.loads((folder/'timing.json').read_bytes())
    assert [i for i,_ in rows]==list(range(2,99,2))
    result['handler_ms']=[round(ms,4) for i,ms in rows]
    return result


if __name__=='__main__':
    original=Path(sys.argv[1]).resolve()
    for i,kind in enumerate(['before','after','after','before']):
        progress(i,4,'8 options, 200 ms poll, '+kind)
        with tempfile.TemporaryDirectory(prefix='poll236-') as d:
            data=measured(Path(d),original if kind=='before' else ROOT)
            print(json.dumps(dict(build=kind,**data,steady=stats(data['handler_ms'][1:]))),flush=True)
    progress(4,4,'All 196 generated state publications reached all eight observers')
