import json,sys,datetime,pickle
T=lambda x:datetime.datetime.fromtimestamp(x).strftime('%H:%M:%S')
ch=[json.loads(l) for l in open(sys.argv[1]+'/f24.jsonl') if l.startswith('["c"')]
p=None
for c in ch:
    if '10:45'<=T(c[1])<='11:25':
        ks=[str(k) for k in range(24900,25901,50)]
        C=sum(c[3][k][0] for k in ks);P=sum(c[3][k][1] for k in ks)
        n=sum(c[3][k]!=p[3][k] for k in ks) if p else None
        print(T(c[1]),int(C),int(P),'d',int(C-(p and sum(p[3][k][0] for k in ks) or C)),int(P-(p and sum(p[3][k][1] for k in ks) or P)),'strikes changed',n)
    p=c
d=pickle.load(open(sys.argv[1]+'/e.pkl','rb'))['2026-12-24'];last=None
for r in d:
    if r[6] and '10:48'<=T(r[0])<='11:22':
        o=r[6][0];k=(o.get('oi_dc'),o.get('oi_dp'))
        if k!=last and o.get('oi_value') is not None:
            last=k;print(T(r[0]),'held' if r[2] else 'flat',r[1],'dc,dp',k,'value',o['oi_value'],'pts',round(r[5][0][3],2),'q',round(r[5][0][1],2),'cover',round(r[3][1],1),'score',r[3][2])
