import json,pathlib,hashlib,subprocess,csv,re
P=pathlib.Path
w=P.cwd()
assert w==P("D:/ApexOptions")
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def git(*cmd):return subprocess.check_output(["git",*cmd],encoding="utf8").strip()
files=set()
for path in ['apex','tests']:
 for p in P(path).rglob('*'):
  if p.suffix in {'.py','.js','.css','.cjs','.html'} and p.is_file() and not {'__pycache__','live','vendor','dist','node_modules','data','fixtures','secrets'}.intersection(p.parts):
   files.add(p)
for k in ['run_apex.py','apex/rules/nifty50_20261125.csv','apex/engine/summit_odds.json','apex/rules/register.json','apex/rules/pool.json','research/audits/doc156/results/verification.json','research/audits/doc156/results/PROGRESS.md','research/release168/passive-live-check-22dec.json','output/pdf/Apex_Seven_Ideas.pdf','output/design/Apex_Seven_Ideas.html']:
 if P(k).is_file():files.add(P(k))
for p in P('docs').iterdir():
 if p.is_file() and p.suffix in {'.md','.json','.zip'} and re.match(r'(50|56|6[012]|69|7[124]|92|95|98|105|113|11[5-9]|12[023]|14[89]|15\d|16\d|17[0-6])_',p.name):files.add(p)
m=json.loads(next(P('docs').glob('176*json')).read_text('utf8'))
print(m.keys())
records={p.as_posix():sha(p) for p in sorted(files)}
changed=m['installed']['files']
assert len(changed)==22
bad=[s for s,(x,y) in changed.items() if records[s]!=y]
ro=list(csv.DictReader(open('apex/rules/nifty50_20261125.csv',encoding='utf-8-sig')))
assert len(ro)==len(set(x['symbol'] for x in ro))==50
print(len(records),bad,round(sum(float(x['weight_pct']) for x in ro),6))
assert not bad
assert records[next(p for p in records if p.endswith('176_PAIRED_TIMINGS_22DEC.zip'))]==m['archive_sha']
tr=git('ls-files','--','apex','tests','run_apex.py','docs','research','output').splitlines()
out=dict(purpose='Review index only. SHA-256 of file bytes in the local tree. Selected sources, tests and evidence, excluding runtime data. No credentials or recordings included.',as_of='2026-12-22 IST',git_HEAD=git('rev-parse','HEAD'),doc176_changed_checked=sorted(changed),doc176_tree_id=m['readback']['sha'],doc176_first_tree_id=m['first_pass']['rev'],scope='Local hashes below are independent of Git normalization. The Doc 176 tree ID comes from its separate 478-file selection. Compare each path individually.',file_count=len(records),files_sha256=records)
p=P('docs/177_REVIEW_INDEX_22DEC.json')
assert not p.exists()
p.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n','utf8')
print(sha(p),len(set(records)-set(tr)),m['metrics']['original150']['block_intervals'])
print('hold',m['scheduled']['all']['completion_ms'],m['metrics']['contended']['all']['completion_ms'])
print('first',[(x[0],x[1]) for x in m['metrics']['original150']['all']['wall'][:2]])
