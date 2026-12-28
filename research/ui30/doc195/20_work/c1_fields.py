"""Corrective step 5: which of its items does each trade already carry? Counts the fields of every trade of the two live books and of the account."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,re,glob,csv,collections,time
R='D:/ApexOptions/'; dec=json.JSONDecoder(); T=time.time(); acc={r['session']:r['book'] for r in csv.DictReader(open(R+'docs/194_DAILY_EXPORT_INDEX_25DEC.csv',encoding='utf-8-sig'))}; acc.update({'2026-11-02':'c20_9x','2026-11-09':'conductor'})
C=collections.defaultdict(lambda:collections.defaultdict(set)); n=collections.defaultdict(set); ex={}
def flat(t):
    for k,v in t.items():
        if v is None or v=='' or v==[] or v=={}: continue
        yield k,v
        if isinstance(v,dict):
            for a,b in v.items():
                if b is not None and b!='' and b!=[]: yield k+'.'+a,b
for p in sorted(glob.glob(R+'data/paper/2026-??-??.json')):
    day=os.path.basename(p)[:10]; s=open(p,encoding='utf-8').read()
    for b in dict.fromkeys(['apex_edge','spot_orb45']+([acc[day]] if day in acc else [])):
        for m in re.finditer(r'"%s"\s*:\s*\{'%re.escape(b),s):
            o,_=dec.raw_decode(s,m.end()-1)
            if isinstance(o,dict) and 'trades' in o: break
        else: continue
        for i,t in enumerate(o['trades']):
            g=(['pair'] if b in ('apex_edge','spot_orb45') else [])+(['account'] if acc.get(day)==b else []); tag=(day,b,i)
            for q in g:
                n[q].add(tag)
                for k,v in flat(t): C[q][k].add(tag); ex[k]=v
    del s
O={q:{k:[len(v),min(v)[0],max(v)[0]] for k,v in C[q].items()} for q in C}; O['n']={q:len(v) for q,v in n.items()}
json.dump(O,open('c1_fields.json','w')); print(O['n'],round(time.time()-T,1),'s')
for k,v in sorted(O['pair'].items()):
    if '.' not in k: print(k,v,'| account',O['account'].get(k,[0])[0],'|',str(ex[k])[:70])
