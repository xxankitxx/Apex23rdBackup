import json,pickle
J=json.load(open('D:/ApexOptions/data/paper/2026-12-24.json',encoding='utf-8'))
t=J['apex_edge']['trades'][0]
for k,v in t.items(): print(k,':',json.dumps(v)[:260])
print(len(J), sum(len(x.get('trades') or []) for x in J.values() if isinstance(x,dict)))
S=pickle.load(open('D:/ApexOptions/research/live23dec/L/slim.pkl','rb')); print(len(S),S[-1])
