import pickle,collections as C
X=pickle.load(open('ex.pkl','rb'))
c=C.Counter(); s=C.Counter()
for d,D in X.items():
    for n,L in D['ev'].items():
        for e in L: (c if n=='conductor' else s)[e['event']]+=1
print('live',c); print('shadow',s)
print('live by day'); 
for d,D in X.items(): print(d,dict(C.Counter(e['event'] for e in D['ev'].get('conductor',[]) if e['event'] not in('summit','entry_review','entry_model','management'))), C.Counter(t.get('src') for t in D['books']['conductor']['trades']))
print('integrity etc'); 
for d,D in X.items():
    for n,L in D['ev'].items():
        for e in L:
            if e['event'] in ('integrity','adjustment','unaffordable','TORN','register_error') or (e['event']=='release' and d>'2026-11-09'): print(d,n,{k:v for k,v in e.items() if k!='t'})
