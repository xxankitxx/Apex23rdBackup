from lib21 import *
import json,pickle,glob
none={}; S='D:/ApexOptions/research/shadow30/agents/'; G={}; days=set()
def add(b,d,a,z,c): G.setdefault((b,d),[]).append((int(a),int(z),float(c)))
for l in open(S+'01_work/hist.jsonl'):
    r=json.loads(l); days.add(r['day'])
    for b in ('apex_edge','edge_breakout','spot_pb45','spot_dc12_t12','edge_gate_trail','edge_gate_only','spot_dual','R|bracket'):
        for x in r['c'].get(b,[]): add(b,r['day'],x[0],x[1],x[4])
d2=set()
for f in glob.glob(S+'02_work/h_*.pkl'):
    R,C,ds=pickle.load(open(f,'rb')); d2|=set(ds)
    for k,n in (('right','orb_right'),(('I6',720),'ft_prem10'),(('I7','mid'),'orbfade'),(('I6c',720),'coin_ft')):
        for x in R.get(k,[]): add(n,x['day'],x['t_in'],x['t_out'],x['cost'])
O=pickle.load(open(S+'03_work/two_hist.pkl','rb'))[1]; d3=set()
for k,v in O.items():
    if k[0]=='0 base' and k[2]=='first':
        d3.add(k[3])
        for x in v: add('dc12_first',k[3],(x[0]+1)*60,(x[2]+1)*60,x[3])
for n,b in (('sq base','squeeze'),('rv base','false_break'),('nb base','noise_brk'),('iv hold 1','itm_vw'),('ch base','channel')):
    v=pickle.load(open(S+'09_work/bench2.pkl','rb')); v=v[0] if isinstance(v,tuple) else v
    for x in v[n]:
        if x[4] is not None and x[5] is not None: add(b,x[0],x[1],x[5],x[4])
        else: none[b]=none.get(b,0)+1
none_=0; d5=set()
for h in (0,1):
    R,ds=pickle.load(open(W+f'y{h}.pkl','rb')); d5|=set(ds)
    for n,d,a,z,c in R: add(n,d,a,z,c)
D=sorted(days&d2&d3&d5); print(len(days),len(d2),len(d3),len(d5),'common',len(D),D[0],D[-1])
print('no price',none)
for v in G.values(): v.sort()
t=[]
for b in sorted({k[0] for k in G}):
    x=[y for d in D for y in G.get((b,d),())]; g=[comp(dayres((b,),G,d)) for d in D]; t.append((b,len(x),sum(y[2]<=0 for y in x),round(np.mean([y[2] for y in x]),2),sum((b,d) in G for d in D),round(np.mean(g),2),round(np.median([(y[1]-y[0])/60 for y in x]),1)))
print(pd.DataFrame(t,columns='book trades lost avg days avg_day hold_min'.split()).to_string()); pickle.dump((G,D),open(W+'two.pkl','wb'))
