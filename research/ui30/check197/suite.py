"""Run Doc 196's test selection unchanged, reporting each finished file to the task monitor.
Keep this audit's output separate from the prior run."""
from pathlib import Path
import json, os, sys
base = Path(__file__).resolve().parent
out = base/'results'
out.mkdir(exist_ok=True)
source = base.parent/'final/run_all.py'
text = source.read_text('utf8')
def report(completed,total):
    f=os.getenv('CODEX_ACTIVITY_FILE')
    if f:
        tmp=Path(f+'.tmp')
        tmp.write_text(json.dumps(dict(stage='Test files checked',completed=completed,total=total)),'utf8')
        tmp.replace(f)
text = text.replace('W = R / "research/ui30/final"', 'W = Path('+repr(str(out))+')')
text = text.replace('for k in files:', 'for i_done,k in enumerate(files,1):').replace('        out.flush()', '        out.flush(); report(i_done,len(files))')
text = text.replace('    for p in L:', '    todo=[p for p in L if p.name not in SKIP_NODE]\n    for i_done,p in enumerate(todo,1):').replace('; out.flush()', '; out.flush(); report(i_done,len(todo))')
exec(compile(text,str(source),'exec'),{'__file__':str(source),'__name__':'__main__','report':report,'Path':Path})
