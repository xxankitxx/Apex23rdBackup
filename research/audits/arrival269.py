"""Private first-publication clocks, including the actual first worker runtime check.

Run with py -3.13 -B research/audits/arrival268.py <control> name pairs.
Windows only. Never attach to a live publication or launch trading.
"""
import hashlib
from contextlib import ExitStack
import importlib.util as spec
import json
import math
import os
from pathlib import Path
import re
import statistics
import subprocess
import sys
import tempfile
import time
from unittest.mock import patch

from observer_pipe235 import generated, BASE, BOOKS, ROOT
from check260 import stats
from channel259 import COUNTERS
import apex
from apex import config, buildstamp


def module(folder, name):
    info = spec.spec_from_file_location('apex.' + name, folder / 'apex' / (name+'.py'))
    obj = spec.module_from_spec(info)
    info.loader.exec_module(obj)
    return obj


def clock_source():
    code = (ROOT/'tests/startup260.cjs').read_text(encoding='utf8')
    fun = code[code.index('function instrumentation()'):code.index('const trial=')]
    marker = 'const r=create.apply(this,args),emit=r.emit;'
    assert fun.count(marker) == 1
    fun = fun.replace(marker,marker+'clock.created=t();')
    return 'Date.now=()=>'+str(BASE*1000)+';('+fun+')();'


def calculate(rows):
    arms = ('before','after')
    out = {}
    assert len(rows) % 2 == 0
    assert all(x['origin']+x['total'] <= y['origin'] for x,y in zip(rows,rows[1:]))
    by = {a: [r for r in rows if r['arm']==a] for a in arms}
    for i in range(len(rows)//2):
        ab = rows[2*i:2*i+2]
        assert [r['arm'] for r in ab] == list(arms[::(-1 if i%2 else 1)])
        assert all(r['trial']==i for r in ab)
        assert ab[0]['origin']+ab[0]['total'] <= ab[1]['origin']
    assert len({r['output'] for r in rows}) == 1
    assert len({r['version'] for r in rows}) == 1
    for r in rows:
        assert all(math.isfinite(r[k]) for k in ('origin','total','stateMs','anchorMs'))
        assert 0<=r['anchorMs']<=r['state']-r['anchor']+.0003
        assert (0 < r['probe'] < r['preload'] < r['listener'] <= r['created']
                <= r['anchor'] < r['state'] <= r['placed'] <= r['finish'] < r['total'])
        assert r['calls'] == 0 and r['image'] is True
        assert r['seq']==2 and r['accepted']==1 and r['count']==8
        assert r['health']==dict.fromkeys(COUNTERS,0)
        assert r['prepared']['verifiedRuntime'] and r['prepared']['builtinBytes']>0
        assert r['prepared']['files']>=16
        assert r['finish']==r['state']+r['stateMs']
    for k in ('probe','preload','listener','created','state','placed','finish','stateMs','total'):
        a,b = [[r[k] for r in by[s]] for s in arms]
        out[k] = dict(before=stats(a),after=stats(b),
            medianDelta=statistics.median(y-x for x,y in zip(a,b)),
            faster=sum(y<x for x,y in zip(a,b)))
    return out


def measure(control,box,pairs):
    roots={'before':control,'after':ROOT}
    envs={}
    runtime={}
    rows=[]
    _,s,a=generated(150,0,4)
    payload=b'anchors\t'+a+b'\n2\t'+s+b'\n'
    source=clock_source()
    # Avoid giving the first arm a one-off cost for the gateway's source label.
    buildstamp.stamp()
    for k,v in roots.items():
        rp=module(v,'observer_prepare')
        cls=module(v,'evidence_recorder').Recorder
        node,_=cls.runtime()
        env=cls.observer_env("268")
        config_check=rp.prepare(cls.SCRIPT,cls.command(node),env)
        assert config_check['verifiedRuntime'] and config_check['builtinBytes'],config_check
        envs[k]=env
        runtime[k]=(rp,cls,config_check)
    assert envs['before']==envs['after']
    flags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS
    for n in range(pairs):
        for key in list(roots)[::(-1 if n%2 else 1)]:
            rp,cls,receipt=runtime[key]
            instance=box/('launch-'+key+str(n))
            instance.mkdir()
            clock=instance/'clock.cjs'
            clock.write_text(source,encoding='utf8')
            fn=cls._startup_runtime
            calls=0
            check=subprocess.check_output
            def counted(*args,**kwargs):
                nonlocal calls
                calls+=1
                return check(*args,**kwargs)
            with patch.dict(sys.modules,{'apex.observer_prepare':rp}), patch.object(apex,'observer_prepare',rp,create=True), \
                 patch.object(subprocess,'check_output',counted), (instance/'log').open('ab') as log, ExitStack() as hold:
                origin=time.perf_counter_ns()
                node,version=fn()
                probe=(time.perf_counter_ns()-origin)/1e6
                assert node
                env=cls.observer_env("268")
                env['TEST_ORIGIN']=str(origin)
                cmd=cls.command(node)
                cmd=[node,'-r',str(clock),*cmd[1:cmd.index(str(cls.SCRIPT))+1],str(instance),str(instance)]
                pins={'hold':hold}
                with cls._launch(cmd,env=env,cwd=instance,**pins,stderr=log,stdout=subprocess.PIPE,creationflags=flags) as p:
                    raw,_=p.communicate(payload,timeout=30)
                    total=(time.perf_counter_ns()-origin)/1e6
                    assert not raw and p.returncode==0 and '--no-lazy' in p.args
                    image=any(f.startswith('--snapshot-blob=') for f in p.args)
                    assert image,(key,image)
            stamp=json.loads((instance/'clocks.json').read_bytes())
            raw=(instance/'current.json').read_bytes()
            j=json.loads(raw)
            assert b'8/8 verified' in (instance/'log').read_bytes()
            assert all(not j[b].get('disabled') for b in BOOKS)
            health={k:j['health'][k] for k in COUNTERS}
            assert all(v==0 for v in health.values())
            rows.append(dict(arm=key,trial=n,origin=origin/1e6,version=version,probe=probe,total=total,
                health=health,prepared=receipt,
                seq=j['health']['sequence'],accepted=j['srObserver']['publications'],count=len(BOOKS),
                calls=calls,image=image,finish=stamp['state']+stamp['stateMs'],output=hashlib.sha256(raw).hexdigest(),**stamp))
            if f:=os.getenv('CODEX_ACTIVITY_FILE'):
                t=Path(f+'.tmp')
                t.write_text(json.dumps(dict(stage='Runtime to first saved publication',completed=len(rows),total=pairs*2)))
                t.replace(f)
    return rows


if __name__=='__main__':
    control=Path(sys.argv[1]).resolve()
    name=sys.argv[2]
    assert control!=ROOT and re.fullmatch('[a-zA-Z0-9]+',name)
    output=ROOT/'docs/evidence269'/(name+'.json')
    assert not output.exists()
    with tempfile.TemporaryDirectory(prefix='apex269-arrival-') as temp, patch.dict(os.environ,{'LOCALAPPDATA':temp}), \
         patch.object(config,'DATA_DIR',temp),patch.object(config,'STATIC_DIR',temp):
        rows=measure(control,Path(temp),int(sys.argv[3]))
        summary=calculate(rows)
        with output.open('x',encoding='utf8') as dest:
            json.dump(dict(rows=rows,summary=summary),dest,indent=1)
        print(summary['probe'],summary['placed'])
