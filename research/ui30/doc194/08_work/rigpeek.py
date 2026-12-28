import gzip,json
for n in ('apex','orb','loss','ce'):
    f=gzip.open(f'D:/ApexOptions/research/ui30/rig/tape/{n}.jsonl.gz','rt',encoding='utf8')
    a=f.readline(); r=json.loads(a); print(n,len(a),list(r)[:12])
    if n=='apex':
        s=r.get('s') or r.get('state') or r
        print({k:(v if len(str(v))<200 else str(v)[:900]) for k,v in s.items() if k in('heroes','eq','fut_book','published_s','now','pos','breadth')})
    c=1
    for l in f:c+=1
    print(c, l[:80])
