"""Offline generated JS regression suite. Pass the frozen Doc 268 source as the first argument."""
import json
import hashlib
import tempfile
import os
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[2]
DEST=ROOT/'docs'/'evidence269'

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
    reference=json.loads((ROOT/'docs/evidence268/verifiedJS.json').read_bytes())
    cmds={k:[a.replace('<control>','<doc267>') for a in row['cmd']] for k,row in reference.items()}
    def previous(base,number):
        ref=scratch/('doc'+str(number-1))
        folder=ROOT/('docs/evidence'+str(number))
        for p in [*base.glob('apex/static/*.js'),base/'apex/session_evidence.cjs',base/'apex/evidence_recorder.py',base/'apex/observer_prepare.py',*base.glob('tests/*.cjs')]:
            target=ref/p.relative_to(base)
            target.parent.mkdir(exist_ok=True,parents=True)
            target.write_bytes(p.read_text(encoding='utf8').encode())
        subprocess.run(['git','apply','--no-index','--whitespace=nowarn',str(folder/'restore-control.patch')],cwd=ref,check=True)
        for file,h in json.loads((folder/'source.json').read_bytes()).items():
            assert hashlib.sha256((ref/file).read_text(encoding='utf8').encode()).hexdigest()==h['before'],file
        return ref

    v267=previous(control,268)
    v266=previous(v267,267)
    v265=previous(v266,266)
    v264=previous(v265,265)
    v263=previous(v264,264)
    v262=previous(v263,263)
    v261=previous(v262,262)
    earlier=previous(v261,261)
    old_flow_control(earlier,scratch)
    for name in sorted(f.stem for f in (ROOT/'tests').glob('*269.cjs') if f.stem not in ('bench269',)):
        if (ROOT/'tests'/(name+'.cjs')).is_file():
            cmds[name]=['node','tests/'+name+'.cjs','<control>']
    dest=DEST/('verifiedJS.json' if len(sys.argv)<3 else 'rerunJS.json')
    assert not dest.exists()
    result={}
    for key,args in cmds.items():
        assert args[0]=='node' and args[1].startswith('tests/') and args[1].endswith('.cjs')
        p=subprocess.run([a.replace('<control>',str(control)).replace('<doc267>',str(v267)).replace('<doc266>',str(v266)).replace('<doc265>',str(v265)).replace('<doc264>',str(v264)).replace('<doc263>',str(v263)).replace('<doc262>',str(v262)).replace('<doc261>',str(v261)).replace('<doc259>',str(scratch)).replace('<doc260>',str(earlier)) for a in args],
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
    with tempfile.TemporaryDirectory(prefix='apex269-check-') as tmp:
        main(Path(tmp))
