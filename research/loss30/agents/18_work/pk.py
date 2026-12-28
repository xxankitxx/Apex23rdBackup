import pickle,json,glob
R='D:/ApexOptions/research/shadow30/agents/'
l=open(R+'01_work/hist.jsonl').readline(); x=json.loads(l); print({k:v[:1] for k,v in x['c'].items()}, x.keys())
for p in ['02_work/h_2025-03.pkl','03_work/two_hist.pkl','04_work/F1.pkl']+[p[len(R):].replace('\\','/') for p in sorted(glob.glob(R+'0[5-9]_work/*hist*'))+sorted(glob.glob(R+'0[5-9]_work/*two*'))+sorted(glob.glob(R+'09_work/*.pkl'))+sorted(glob.glob(R+'07_work/*.pkl'))]:
    if not p.endswith('.pkl'): print(p); continue
    try: o=pickle.load(open(R+p,'rb'))
    except Exception as e: print(p,e); continue
    print('==',p,type(o)); print((o.head(2).to_string() if hasattr(o,'head') else str(list(o.items())[:1] if isinstance(o,dict) else o[:1]))[:700])
