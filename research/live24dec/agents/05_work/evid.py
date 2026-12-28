import json,collections,re
c=collections.defaultdict(collections.Counter)
for ln in open('D:/ApexOptions/data/evidence/2026-12-24.jsonl',encoding='utf8'):
    try: r=json.loads(ln)
    except Exception: continue
    s=(r['at']+19800)%86400
    if not 34200<=s<55500: continue
    w='before' if s<45208 else 'after'; k=c[w]; k['n']+=1; k['halted']+=bool(r.get('halted')); k['read:'+str((r.get('reading') or [0]*4)[3])]+=1
    d=' '.join(map(str,r.get('dials') or [])); m=re.search(r'missing ([^,"]*(?:, [A-Z][^,]*)*)',d)
    k['miss:'+(m.group(1)[:90] if m else 'none')]+=1; k['prices empty']+=not r.get('prices'); k['guard:'+str(r.get('guard'))[:50]]+=1
for w in c: print(w,[(a,round(b/c[w]['n'],3)) for a,b in c[w].most_common(14)],c[w]['n'])
