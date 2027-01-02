"""Generated states only. No shared-memory writer or live process."""
from types import SimpleNamespace
from unittest.mock import Mock
import subprocess
import sys
from pathlib import Path
import pytest

from apex.evidence_recorder import Recorder


def test_first_slot_needs_no_prior_notification_or_timer():
    r = Recorder(Mock())
    r.readings = False
    r._ready = Mock()
    p, reader = Mock(), Mock()
    p.poll.return_value = None
    backup = SimpleNamespace(helper=None, next_check=float('inf'), pending=None)
    waits = []

    def wait(timeout):
        waits.append(timeout)
        if len(waits) == 3:
            r.done.set()
        return False

    r._ready.wait.side_effect = wait
    reader.read.side_effect = [(2, b'first'), (2, None)]
    r._poll_while_running(p, reader, backup)
    assert waits[0] == 0
    assert 0 <= waits[1] <= r.POLL_S and 0 <= waits[2] <= r.POLL_S
    assert reader.read.call_count == 2
    p.stdin.write.assert_called_once_with(b'2\tfirst\n')
    p.stdin.flush.assert_called_once()


def test_existing_stop_wins_before_initial_handoff():
    r = Recorder(Mock())
    r._ready = Mock()
    r.done.set()
    p, reader = Mock(), Mock()
    r._poll_while_running(p, reader, None)
    reader.read.assert_not_called()
    p.stdin.write.assert_not_called()


@pytest.mark.skipif(sys.platform != "win32", reason="Local Windows precompilation")
def test_empty_stream_cache_and_fallback(tmp_path,monkeypatch):
    from apex import observer_prepare as helper
    from apex import config
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path/'local'))
    monkeypatch.delenv("NODE_DISABLE_COMPILE_CACHE",raising=False)
    monkeypatch.delenv("APEX_SR_PAPER_ON",raising=False)
    monkeypatch.setattr(config, "DATA_DIR", str(tmp_path))
    monkeypatch.setattr(config, "STATIC_DIR", str(tmp_path/'static'))
    node,_=Recorder.runtime()
    assert node
    if "--single-threaded" in Recorder.command(node):
        pytest.skip('Single-core fallback')
    if subprocess.check_output([node,'-p',"typeof require('node:module').enableCompileCache"],
                               creationflags=subprocess.CREATE_NO_WINDOW).strip()!=b'function':
        pytest.skip('Original launcher on older Node')
    env=Recorder.observer_env('260')
    cmd=Recorder.command(node)
    script=Recorder.SCRIPT
    assert helper.apply(script,cmd,env)==(cmd,env)
    out=helper.prepare(script,cmd,env)
    assert out['files']>=16
    warmed, local=helper.apply(script,cmd,env)
    assert warmed[1]=='--no-lazy' and warmed[2:]==cmd[1:]
    assert 'NODE_COMPILE_CACHE' not in env and 'NODE_COMPILE_CACHE' in local
    assert helper.apply(script,cmd,dict(env,APEX_GATEWAY_BUILD_ID=''))[0]==cmd
    other='12345678' if env['APEX_GATEWAY_BUILD_ID']!='12345678' else '87654321'
    assert helper.apply(script,cmd,dict(env,APEX_GATEWAY_BUILD_ID=other))[0]==cmd
    for c in ([node,'--version'],[node,'--single-threaded',*cmd[1:]]):
        assert helper.apply(script,c,env)==(c,env)
    with monkeypatch.context() as opts:
        opts.setenv("NODE_DISABLE_COMPILE_CACHE",'1')
        assert helper.apply(script,cmd,env)==(cmd,env)
    # An exact one-day generated receipt comparison. The actual launcher
    # sees the same input, observer tag, app identifier and fixed clocks.
    import json
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]/'research/audits'))
    import observer_pipe235 as fixture
    q=[]
    for i in range(49):
        seq, data, depth = fixture.generated(150,i,4)
        if i==48:
            state=json.loads(data)
            state.update(feed='DONE',phase='CLOSED')
            data=json.dumps(state).encode()
        if depth:
            q.append(b'anchors\t'+depth+b'\n')
        q.append(str(seq).encode()+b'\t'+data+b'\n')
    hook=tmp_path/'time.cjs'
    hook.write_text('''
const readline=require('node:readline'),create=readline.createInterface;
let t='''+str(fixture.BASE*1000)+''';
Date.now=()=>t;
readline.createInterface=function(...args){
  const p=create.apply(this,args),emit=p.emit;
  p.emit=function(key,...values){
    if(key==='line'&&!values[0].startsWith('anchors')){
      t=JSON.parse(values[0].slice(values[0].indexOf('\\t')+1)).published_s*1000;
    }
    return emit.call(this,key,...values);
  };
  return p;
};
''',encoding='utf8')
    def capture(name,eager):
        work=tmp_path/name
        work.mkdir()
        args=[cmd[0],'-r',str(hook),*cmd[1:cmd.index(str(script))+1],str(work),str(work)]
        with monkeypatch.context() as opts:
            if not eager:
                opts.setenv('NODE_DISABLE_COMPILE_CACHE','1')
            with Recorder._launch(args, env=env, cwd=work, stderr=subprocess.PIPE,
                                  stdout=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW) as p:
                assert ('--no-lazy' in p.args)==eager
                stdout,err=p.communicate(input=b''.join(q),timeout=45)
                assert p.returncode==0 and not stdout and b'8/8 verified' in err and b'failure' not in err
        raw={p.name:p.read_bytes() for p in work.iterdir()}
        final=json.loads(raw['current.json'])
        assert final['srObserver']['publications']==49 and final['health']['gaps']==0
        assert final['health']['sequence']==98 and len(raw)>10
        return raw
    assert capture('baseline',False)==capture('prepared',True)
    marker=Path(local['NODE_COMPILE_CACHE']).parent/'ready'
    marker.unlink()
    assert helper.apply(script,cmd,env)==(cmd,env)
    assert not Recorder.directory().exists()
