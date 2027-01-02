"""Offline generated JS regression suite. Pass the frozen Doc 261 source as the first argument."""
import json
import hashlib
import tempfile
import os
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[2]
DEST=ROOT/'docs'/'evidence262'

def old_flow_control(base,scratch):
    """flow260 counts exactly 720 eliminated calls vs Doc 259. Recreate only its two inputs."""
    manifest=json.loads((ROOT/'docs/evidence260/source.json').read_bytes())
    patch=(ROOT/'docs/evidence260/restore-control.patch').read_text(encoding='utf8')
    digest=lambda b:hashlib.sha256(b).hexdigest()
    for file in ('apex/static/insight-flows.js','apex/static/insight-model.js'):
        start=patch.index('--- a/'+file+'\n')
        end=patch.find('\n--- a/',start)
        diff=patch[start:end+1] if end>=0 else patch[start:]
        content=(base/file).read_text(encoding='utf8').encode()
        assert digest(content)==manifest[file]['after']
        target=scratch/file
        target.parent.mkdir(exist_ok=True,parents=True)
        target.write_bytes(content)
        subprocess.run(['git','apply','--no-index','--whitespace=nowarn','-'],cwd=scratch,
                       input=diff.encode(),check=True)
        assert digest(target.read_text(encoding='utf8').encode())==manifest[file]['before']

def main(scratch):
    control=Path(sys.argv[1]).resolve()
    assert (control/'apex/session_evidence.cjs').is_file() and not control.samefile(ROOT)
    reference=json.loads((ROOT/'docs/evidence260/jscheck.json').read_bytes())
    cmds={k:row['cmd'] for k,row in reference.items()}
    for name in ('history261','score261','snapshot261','level261','books261'):
        if (ROOT/'tests'/(name+'.cjs')).exists():
            cmds[name]=['node','tests/'+name+'.cjs','<control>']
    earlier=scratch/'doc260'
    for file,h in json.loads((ROOT/'docs/evidence261/source.json').read_bytes()).items():
        src=control/file
        target=earlier/file
        target.parent.mkdir(exist_ok=True,parents=True)
        target.write_bytes(src.read_text(encoding='utf8').encode())
    for file in (control/'apex/static').glob('*.js'):
        (earlier/'apex/static'/file.name).write_bytes(file.read_text(encoding='utf8').encode())
    subprocess.run(['git','apply','--no-index','--whitespace=nowarn',str(ROOT/'docs/evidence261/restore-control.patch')],cwd=earlier,check=True)
    for file,h in json.loads((ROOT/'docs/evidence261/source.json').read_bytes()).items():
        assert hashlib.sha256((earlier/file).read_text(encoding='utf8').encode()).hexdigest()==h['before'],file
    old_flow_control(earlier,scratch)
    for key in ('snapshot261','history261','books261','level261','score261'):
        cmds[key][-1]='<doc260>'
    for name in ('first262','work262','format262','history262','calc262','encode262','hooks262'):
        cmds[name]=['node','tests/'+name+'.cjs','<control>']

    cmds['flow260']=['node','tests/flow260.cjs','<doc259>']
    dest=DEST/('verifiedJS.json' if len(sys.argv)<3 else 'rerunJS.json')
    assert not dest.exists()
    result={}
    for key,args in cmds.items():
        assert args[0]=='node' and args[1].startswith('tests/') and args[1].endswith('.cjs')
        p=subprocess.run([a.replace('<control>',str(control)).replace('<doc259>',str(scratch)).replace('<doc260>',str(earlier)) for a in args],
                         cwd=ROOT,capture_output=True,text=True,encoding='utf8',
                         errors='replace',timeout=90,creationflags=subprocess.CREATE_NO_WINDOW)
        text=(p.stdout+p.stderr).replace(str(control),'<control>').replace(str(ROOT),'<root>').replace(str(scratch),'<doc259>')
        if p.returncode:
            print(key,text[-800:],flush=True)
        result[key]=dict(cmd=args,exit=p.returncode,result=text)
        if name:=os.getenv('CODEX_ACTIVITY_FILE'):
            tmp=Path(name+'.next')
            tmp.write_text(json.dumps(dict(stage=key,completed=len(result),total=len(cmds))))
            tmp.replace(name)
    with dest.open('x',encoding='utf8') as f:
        json.dump(result,f,indent=1)
    bad=[k for k,v in result.items() if v['exit']]
    print(len(result),'checked, failed:',bad)
    assert not bad

if __name__=='__main__':
    with tempfile.TemporaryDirectory(prefix='apex262-check-') as tmp:
        main(Path(tmp))
