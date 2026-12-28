import json,re,csv,hashlib,zipfile,os,glob,time,collections
R='D:/ApexOptions/'
D=open(R+'docs/194_LIVE_UI_SCORES_AND_TRADE_FORENSICS_25DEC.md',encoding='utf8').read()
F={x['workspace_file']:x['sha256'] for x in csv.DictReader(open(R+'docs/194D_FILE_FINGERPRINTS_25DEC.csv',encoding='utf-8-sig'))}
names={p.split('/')[-1] for p in F}
print('cited, not fingerprinted',sorted({f for f in re.findall(r'([\w-]+\.(?:js|cjs|py|css|html))\b',D) if f not in names}))
z=zipfile.ZipFile(R+'docs/194_CLAUDE_HANDOVER_25DEC.zip')
print('zip same',[(n,hashlib.sha256(z.read(n)).digest()==hashlib.sha256(open(R+'docs/'+n,'rb').read()).digest()) for n in z.namelist()])
new=[(p,time.ctime(os.path.getmtime(p))) for p in glob.glob(R+'apex/**/*',recursive=True) if os.path.isfile(p) and '__pycache__' not in p and os.path.getmtime(p)>time.mktime((2026,12,25,8,0,0,0,0,-1))]
print('apex files changed since 08:00 today',new[:10])
rows=[json.loads(l) for l in open(R+'data/paper/readings_2026-12-24.jsonl',encoding='utf8')]
print([r['held'] for r in rows if r['held']][:1])
def present(r): return tuple(r.get(k) is not None for k in('now','forecast','watch','premium','lab'))
P=[present(r) for r in rows];print('minutes',len(P),'set of answering readings changed',sum(a!=b for a,b in zip(P,P[1:])),collections.Counter(sum(p) for p in P))
