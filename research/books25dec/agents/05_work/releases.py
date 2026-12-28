import glob,json,re,collections,os
C=collections.Counter(); D=collections.Counter(); ex=[]; ev=collections.Counter()
for p in glob.glob('D:/ApexOptions/data/paper/conductor*_2026-*.jsonl')+glob.glob('D:/ApexOptions/data/paper/trial*_2026-*.jsonl'):
    day=re.search(r'2026-\d\d-\d\d',p)[0]
    for l in open(p,encoding='utf-8'):
        if '"release"' not in l: continue
        r=json.loads(l)
        if r.get('event')!='release': continue
        w=re.sub(r'\d+(\.\d+)?','#',str(r.get('why')))[:110]; C[w]+=1
        if 'lapsed' in w: D[day]+=1; ex.append((day,r['time'],r['book'],r['key'],r['why'],os.path.basename(p)))
for w,n in C.most_common(25): print(n,w)
print(sorted(D.items())); u={(d,t,b,k):w for d,t,b,k,w,_ in ex}; print(len(u)); 
json.dump([list(k)+[v] for k,v in sorted(u.items())],open('lapses.json','w'),indent=0)
for k,v in sorted(u.items()):
    if k[0]!='2026-11-09': print(k,v)
