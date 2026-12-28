import json,glob,collections as C,sys,pickle,numpy as np
sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B
s={}
for f in glob.glob('D:/ApexOptions/data/paper/*_2026-12-24.jsonl'):
    if not any(k in f for k in('conductor','trial_')): continue
    for l in open(f,encoding='utf-8'):
        if '"event": "path"' in l:
            e=json.loads(l); s[(round(e['t'],1),e['key'],f)]=e
print('path rows 24 Dec',len(s),C.Counter(e['bid_basis'] for e in s.values()))
for k in('conductor_2026','conductor_pf','conductor_y23','conductor_p4','conductor_pp'):
    print(k,C.Counter(e['bid_basis'] for (t,kk,f),e in s.items() if k in f))
X=pickle.load(open('ex.pkl','rb')); R=[]
for d,D in X.items():
    if d not in B.days(): continue
    day=B.day(d)
    for n in ('conductor',):
        for t in D['books'][n]['trades']:
            k=day.ix.get(t['key']); 
            if k is None: continue
            i,j=day.sec(t['t_in']),day.sec(t['t_out'])
            R.append((t['qty'],day.askq[k,i],day.bidq[k,j],t['entry'],d,(day.ask[k,i]/t['entry']-1)*100,(day.bid[k,j]/t['exit']-1)*100,t['time_in'],t['key'][-8:]))
q=np.array([r[:4]+r[5:7] for r in R],float); print('live trades',len(q),'qty median/95/max',np.nanpercentile(q[:,0],[50,95,100]))
print('order above best-ask qty',np.mean(q[:,0]>q[:,1]).round(2),'above best-bid qty',np.mean(q[:,0]>q[:,2]).round(2),'above 5x best bid',np.mean(q[:,0]>5*q[:,2]).round(3))
print('ask against booked buy %',np.nanmean(q[:,4]).round(3),'bid against booked sale %',np.nanmean(q[:,5]).round(3)); print('biggest',sorted(R,key=lambda r:-r[0])[:5])
