from pathlib import Path
import json, hashlib
from collections import Counter
R=Path(__file__).resolve().parents[2];O=R/'research/audits/doc113_results'
a=json.loads((R/'research/audits/doc111_results/forensic_summary.json').read_text())
b=json.loads((O/'forensic_summary.json').read_text())
i=json.loads((O/'independent.json').read_text())
v=json.loads((O/'500_agents_verdicts.json').read_text())
out={}
out['reproduced_summary_equal']=a==b
out['published_hashes']={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in ['docs/112_CHATGPT_HANDOFF_CODE_AND_REPORTS_VERIFICATION_25NOV.md','research/audits/build_doc112.py','docs/111_500_AGENT_FORENSIC_VERIFICATION_OF_DOC110_AND_CODEBASE_FOR_CHATGPT_25NOV.md']}
out['reserved_rows']=[x['agent_id'] for x in v if x['target'] in ('reserved','slot','extra')]
out['sweep_counts']=dict(Counter(g['set'] for g in b['sweep_grid']))
out['coverage']={bk:dict(present=sum(d['books'][bk]['present'] for d in i['coverage']),with_trades=sum(d['books'][bk]['n']>0 for d in i['coverage']),first=next(d['day'] for d in i['coverage'] if d['books'][bk]['present'])) for bk in i['coverage'][0]['books']}
out['guard_diffs']=[dict(day=g['day'],delta=round(g['gross']-n['gross'],2)) for g,n in zip(i['rows'][::2],i['rows'][1::2]) if g['gross']!=n['gross']]
out['nov17_share']=next(r['gross'] for r in i['rows'] if r['label']=='guard' and r['day']=='2026-11-17')/i['totals']['guard']['gross']
out['sweep_improvements']=[g for g in b['sweep_grid'] if g['set']=='prod_regime_24d' and g['pnl']>532129]
out['be_clipped_not_lost']=sum(t['exit_1s_ret']>0 for t in b['winners_killed_by_1s_be'])
out['stall_still_winning']=sum(t['real_91s_ret']>0 for t in b['winners_killed_by_stall_90'])
out['stall_improved']=sum(t['real_91s_ret']>=t['orig_ret'] for t in b['winners_killed_by_stall_90'])
(O/'metrics.json').write_text(json.dumps(out,indent=2))
print(json.dumps(out,indent=2))
