import json,glob,numpy as np
real=None; O=dict(A=[],F=[],B=[])
for f in glob.glob('luck_*.json'):
    j=json.load(open(f)); real=j['real']; [O[m].extend(j[m]) for m in O]
for m in O:
    for f in glob.glob(f'null_{m}_*.json'): O[m]+=json.load(open(f))
json.dump(dict(real=real,**O),open('luck_all.json','w'))
for m,o in O.items():
    print(m,len(o))
    for k in real: v=np.array([x[k] for x in o]); print('  ',k,'real',round(real[k]),'luck 5/50/95',np.percentile(v,[5,50,95]).round(),'as good or better',int((v>=real[k]-.01).sum()),'| growing x:',np.exp(np.percentile(v,[5,50,95])/100).round(1) if 'grow' in k else '')
import sim; L=sim.L
t=[x for x in L.acct(['apex_edge','orb_right','sq_expand','rev_fbreak'])['trades'] if x.get('how')]
for d in(True,False):
    c=[x['cost'] for x in t if x['dear']==d]; print('dear' if d else 'fair',len(c),'lost',sum(q<=0 for q in c),'avg',np.mean(c).round(2))
