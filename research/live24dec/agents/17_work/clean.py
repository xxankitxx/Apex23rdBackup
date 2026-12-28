import json,collections
d=json.load(open(r'D:/ApexOptions/data/paper/2026-12-24.json',encoding='utf8')); D={'spot_dc12_t12_1130','spot_dc12_t12_nolock','spot_dc12_t12_first_r003','conductor_nd','conductor_p1','t28_all','fade_switch_r002'}
G=1798103886,1798104031; r=[]; held=[]
for b,v in d.items():
    for t in v['trades']:
        if t['t_in']<1798096833: continue
        if t['t_in']<G[1] and t['t_out']>G[0]: held.append((b,t['time_in'],t['time_out'],t['rr'],t['ret_pct'])); continue
        r.append((b,t['ret_pct'],t['rr'],t['t_in']))
print('held through feed drop',held)
def s(n,x): print(n,len(x),'lost',sum(y[1]<=0 for y in x),'lost after .51',sum(y[1]-.51<0 for y in x),'mean %+.2f net %+.2f'%(sum(y[1] for y in x)/len(x),sum(y[1] for y in x)/len(x)-.51))
s('all',r); u=[y for y in r if y[0] not in D]; s('without copies',u); print(len({y[0] for y in u}),'books')
for q in('CE','PE'): s(q,[y for y in u if y[2]==q])
c=collections.defaultdict(float)
for y in u: c[y[0]]+=y[1]
print('books down',sum(v<=0 for v in c.values()),'up',sum(v>0 for v in c.values()))
