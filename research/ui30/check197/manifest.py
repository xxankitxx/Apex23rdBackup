"""Enumerate the source and QA files changed during this check, independent of old worktree changes."""
from pathlib import Path
from datetime import datetime
import hashlib,re
D=Path(__file__).resolve().parent
R=D.parents[2]
files=["apex/engine_main.py","apex/static/app.js","apex/static/commentary.js","apex/static/dashboard-health.js","apex/static/index.html","apex/static/insight-model.js","apex/static/insights.js","apex/static/live-card.css","apex/static/live-card.js","apex/static/panels.js","apex/static/session-panel.js","apex/static/style.css","apex/static/voice.js","research/summit16dec/ranges/ranges.json","research/ui30/break/MENDED.md","research/ui30/build/B6_work/css.py","research/ui30/build/B6_work/mk.py","tests/dashboard_169.cjs","tests/doc194_missing_cases_25dec.cjs","tests/giveback_195.cjs","tests/health_card_25dec.cjs","tests/ideas184_accounts.cjs","tests/ideas184_model.cjs","tests/ideas184_surfaces.cjs","tests/ideas186_accounts.cjs","tests/js/forecast_headline_test.js","tests/js/lab_payload_contract_test.js","tests/live_view_25dec.cjs","tests/mend_25dec.cjs","tests/mend_page2_25dec.cjs","tests/page188_cost.cjs","tests/peer171.cjs","tests/test172_probes.py","tests/test_forecast_repairs.py","tests/trade_view_25dec.cjs"]
def rel(p):
    return p.relative_to(R).as_posix()
head=['# File manifest · 26 December 2026','','[Return to the verification report](REPORT.md)','','These are the files written by this pass. Existing worktree changes are excluded. Paths are relative to the repository root. The manifest omits itself from the hash list. The Summit ranges JSON is a refreshed parity output.','','## Dashboard, generators, tests and repair log','','| File | SHA-256 |','|---|---|']
def row(p):
    return '| ['+rel(p)+'](../../../'+rel(p)+') | '+hashlib.sha256(p.read_bytes()).hexdigest()+' |'
head+=[row(R/f) for f in files]
head+=['','## Review scripts and evidence','','| File | SHA-256 |','|---|---|']
for p in sorted(D.rglob('*')):
    if not p.is_file() or p.name=='FILES.md' or 'work' in p.parts: continue
    head.append(row(p))
head+=['','## Graphify output','', 'The local index update wrote the following generated paths. No code was edited in that directory.','']
for p in sorted((R/'graphify-out').rglob('*')):
    if p.is_file() and p.stat().st_mtime>=datetime(2026,12,26,10,26).timestamp():
        head.append('- '+rel(p))
(D/'FILES.md').write_text('\n'.join(head)+'\n','utf8')
for filename in (D/'REPORT.md',D/'FILES.md'):
    missing=[s for s in re.findall(r'\]\(([^)]+)\)',filename.read_text('utf8')) if not (D/s.split('#')[0]).exists()]
    print(filename.name,'missing links',missing[:10])
