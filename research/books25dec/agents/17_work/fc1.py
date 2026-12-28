# per day: skipped seconds, null rate per feature, outcomes; keep compact table
import json,glob,os,pickle,numpy as np,sys
sys.path.insert(0,'D:/ApexOptions'); os.environ['APEX_PORT']='9870'
from apex.predict.features import NAMES
P='D:/ApexOptions/data/paper/'; allr=[]; 
print('day n_samples model cutoff | null% of', 'mom5 mom30 mom60 mom300 cash30 sfut30 br30 brsf30 dimb dimb30 rv60 rv300 strad60 strad300 om10 om30 om60')
sel=[NAMES.index(x) for x in 'mom5 mom30 mom60 mom300 cash30 sfut30 br30 brsf30 dimb dimb30 rv60 rv300 strad60 strad300 om10 om30 om60'.split()]
tot=[]
for f in sorted(glob.glob(P+'forecasts_*.jsonl')):
    day=f[-16:-6]; oc={}
    for l in open(P+f'outcomes_{day}.jsonl',encoding='utf-8'):
        try: o=json.loads(l)
        except: continue
        if o.get('kind')=='outcome': oc[o['forecast_id']]=(o['status'],(o.get('first') or {}).get('300') if o.get('first') else None,o['t'])
    F=[];n=0
    for l in open(f,encoding='utf-8'):
        try: r=json.loads(l)
        except: continue
        x=r['features']; nul=np.array([v is None for v in x])
        F.append(nul); 
        allr.append((day,r['issued_t'],r['instrument'],r['role'],r['forecast']['pT']['300'],r['forecast']['pA']['300'],r['forecast']['edge'],(r.get('extra') or {}).get('edge_cal'),r['forecast_id'],oc.get(r['forecast_id'],(None,None,None)),nul.sum(),(r.get('extra') or {}).get('tag'),(r.get('extra') or {}).get('signal_id')))
        m=(r['model'],r['training_cutoff'])
    F=np.array(F); print(day,len(F),*m,'|',*(100*F[:,sel].mean(0)).round().astype(int),'| any',round(100*F.any(1).mean()),flush=True)
    tot.append((day,F.mean(0)))
pickle.dump(allr,open('fc.pkl','wb')); 
M=np.mean([t[1] for t in tot],0); print({n:round(100*v,1) for n,v in zip(NAMES,M)})
