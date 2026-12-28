# all finished forecasts since 11 Nov, compact
import json,glob,pandas as pd
P='D:/ApexOptions/data/paper/'; R=[]
for f in sorted(glob.glob(P+'forecasts_*.jsonl')):
    day=f[-16:-6]; oc={}
    try:
        for l in open(P+f'outcomes_{day}.jsonl',encoding='utf-8'):
            try:o=json.loads(l)
            except Exception: continue
            if o.get('kind')=='outcome': oc[o['forecast_id']]=(o['status'],(o.get('first') or {}).get('300'),o.get('peak'),o.get('trough'))
    except FileNotFoundError: pass
    for l in open(f,encoding='utf-8'):
        try:r=json.loads(l)
        except Exception: continue
        x=r.get('extra') or {}; p=r['forecast']; s=oc.get(r['forecast_id'],(None,)*4)
        R.append((day,r['issued_t'],r['instrument'],r['role'],p['pT']['300'],p['pA']['300'],p['pT']['60'],p['pA']['60'],p['edge'],x.get('edge_cal'),x.get('tag'),r['model'],r['training_cutoff'],*s))
d=pd.DataFrame(R,columns='day t inst role pT pA pT60 pA60 edge edge_cal tag model cutoff st first peak trough'.split())
for c in('inst','role','tag','model','cutoff','st','first','day'): d[c]=d[c].astype('category')
d.to_pickle('fc.pkl'); print(len(d)); print(d.groupby('role',observed=True).size()); print(d.groupby(['model','cutoff'],observed=True).day.agg(['min' if 0 else 'size'])); print(d['first'].value_counts(dropna=False),d.st.value_counts(dropna=False))
