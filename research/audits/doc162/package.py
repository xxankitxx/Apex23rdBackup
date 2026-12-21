"""Assemble a local, reviewer-facing Doc 162 ZIP using only named artifacts."""
from pathlib import Path
import hashlib
import csv
import re
import zipfile

here=Path(__file__).resolve().parent
root=here.parents[2]
digest=lambda b:hashlib.sha256(b).hexdigest()
with (here/'evidence/source_sha256.csv').open(encoding='utf-8-sig') as file:
    inputs={r['path']:r['sha256'] for r in csv.DictReader(file)}
for p,h in inputs.items():
    assert digest((root/p).read_bytes())==h,p
parts=['# Code review | Selected excerpts',
       'Private project material. These are source snapshots for inspection, not launch instructions. The production and experimental paths have different purposes. Line numbers are one-based and inclusive. See evidence/source_sha256.csv for full source hashes. Dependencies outside these excerpts are omitted.']
for topic,path,start,end in [
    ('Default selection','run_apex.py',90,97),
    ('Policy configuration','apex/config.py',714,740),
    ('Per-option friction, paths, veto and observations','apex/engine/summit_entry.py',14,None),
    ('Clock, peer definition, management and Pressure exit','apex/engine/summit_policy.py',14,None),
    ('Confirmation of opposing turn','apex/engine/council/summit_turn.py',10,None),
    ('How an exit price becomes cash','apex/engine/paper.py',1797,1817),
    ('Probability target and limits','apex/engine/summit_odds.py',1,None),
    ('Book alignment and alias checks','apex/engine/alignment.py',1,None),
    ('Minute swings and ordered confirmation','apex/option_swings.py',16,98),
    ('Constituents and disjoint returns','apex/static/insight-stocks.js',1,None),
    ('Price retests and AVWAP scoring','apex/static/insight-levels.js',105,412),
    ('Queues, OI and relative IV','apex/static/insight-flows.js',1,None),
    ('Grade, decision chronology and frozen snapshots','apex/static/insight-model.js',1,None),
    ('Experimental only, Document 156','research/audits/doc156/policy.py',15,None),
]:
    s=(root/path).read_text(encoding='utf-8-sig').splitlines()
    last=end or len(s)
    assert last<=len(s) and path in inputs
    parts += ['## '+topic,f'`{path}` lines {start}-{last}',
              '```'+('python' if path.endswith('.py') else 'javascript')+'\n'+'\n'.join(s[start-1:last])+'\n```']
entries={'code_review.md':('\n\n'.join(parts)+'\n').encode()}
for file in ['docs/162_APEXOPTIONS_ENGINEERING_REVIEW_19_TO_21_DEC.md','output/pdf/162_ApexOptions_Engineering_Review.pdf',
             'output/design/Apex_Live_Score_Ledger.png']:
    entries[file]=(root/file).read_bytes()
for p in sorted((here/'evidence').iterdir()):
    assert p.suffix in {'.json','.csv'}
    entries['evidence/'+p.name]=p.read_bytes()
entries['check_bundle.py']=(here/'check_bundle.py').read_bytes()
entries['repository/verify.py.txt']=(here/'verify.py').read_bytes()
entries['READ_ME_FIRST.md']='''# ApexOptions | 19-21 December 2026

This private bundle includes proprietary strategy logic, historical research summaries and paper-trade details. Keep it within the intended review.

## Independent review brief for Claude or Gemini

Please examine Document 162, the selected source excerpts and the accompanying evidence independently. Test the strongest claims against the numbers first. Report any mathematical error, look-ahead, state leakage, execution optimism, double counting, data gap or unsupported inference you can demonstrate. Separate apparent defects from performance questions requiring new observations.

For every important issue give the exact file, symbol or CSV row, the smallest reproducer, expected and observed behaviour, the scale of the effect, a correction and an acceptance test. Explain what held up to scrutiny. Distinguish the earlier historical exit study, the four paper accounts active on 21 December, the experimental policies in Document 156 and the advisory dashboard added later. Preserve option buying, all-in sizing and the owner's restriction on new time-of-day walls. No live changes, market replays or account switches are requested.

## Contents

- Read the PDF in output/pdf or the Markdown document in docs. The review checklist is on page 21.
- code_review.md contains selected source text. It is not the complete repository. The standalone excerpts do not form an executable application.
- evidence/daily_149.csv and daily_150.csv contain the 41 common scored dates per study. A blank depth figure means unavailable. Each row assumes fresh daily capital. The controls differ on 3 November.
- comparisons.csv aggregates equal dates across all policies per study and price basis. Inspect selected_trades_150.csv for the control and the two-exit challenger, including the three opposing-pressure exits.
- paper_21dec.csv includes all four accounts. fill_depth.json gives the lead account's five-level observations for the three buys and sells. triggers_21dec.csv is the full lead entry-model funnel. The economic outcomes are shared.
- The two minute CSVs contain selected fields from 374 engine records each. probability_marks.csv contains repeated marks, with one total weight per trade. checks.json stores the expected aggregates.
- source_sha256.csv fingerprints original inputs. MANIFEST.sha256 fingerprints packaged files. These lists are integrity checks, not signatures or independent attestations of origin.

## Offline check

After extraction use Python 3.10+ and run `python -B check_bundle.py` from the extracted directory. No third-party packages or network access are needed. The script checks internal consistency without starting the application. It cannot establish the correctness of the original capture, a fill or a forecast. The original extraction script is included as text under repository. It requires the ApexOptions workspace and is unnecessary for the portable check.
'''.encode()
sensitive=re.compile(r'(?i)(?:[a-z]:[\\/]users[\\/]|bearer\s+[A-Za-z0-9_.-]{10,}|(?:api_key|access_token|secret_key|session_key|password)\s*[:=]\s*["\x27][^"\x27]{4,}|-----BEGIN [^\n]*PRIVATE KEY)')
for name,contents in entries.items():
    if name.endswith(('.md','.py','.csv','.txt','.json')):
        assert not sensitive.search(contents.decode('utf-8-sig')),name
entries['MANIFEST.sha256']=''.join(f'{digest(raw)}  {name}\n' for name,raw in sorted(entries.items())).encode()
out=root/'output/162_ApexOptions_Independent_Review.zip'
with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as bundle:
    for name,raw in sorted(entries.items()):
        bundle.writestr(name,raw)
print(out,len(entries),out.stat().st_size,digest(out.read_bytes()))
