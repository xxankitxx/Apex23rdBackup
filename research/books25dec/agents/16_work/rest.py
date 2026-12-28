import pickle,re,os,sys,json,numpy as np,pandas as pd
L=pickle.load(open('tr.pkl','rb'))
# lapses with a stalled engine: day 13 Nov
print('fwd book:'); F=[t for t in L if t['book']=='t28_fwd' and t['pb']]; G=[t for t in L if t['book']=='t28_gap' and t['pb']]
C=None; n=ok=0; rr=[]
for t in F:
    if not os.path.exists(f"c/{t['day']}.npz"): continue
    if C is None or C[0]!=t['day']: C=(t['day'],dict(np.load(f"c/{t['day']}.npz")))
    z=C[1]; i=int(t['trigger_t']-int(z['base'])) if t['trigger_t'] else int(t['t_in']-int(z['base'])); p=t['pb']; same=p['d']==z['d'][i]
    rr.append(dict(day=t['day'],same=same,do=p['origin']-z['org'][i],de=p['ext_px']-z['ext'][i],f=p['f'],rng=p['rng'],i=i,sp=(t['spot_in'] or np.nan)-z['sp'][i]))
r=pd.DataFrame(rr); print(len(r),'same side as the Nifty window',r.same.mean(),'origin diff (same side)',r[r.same].do.abs().describe().round(1).to_dict()); print('stored f outside zone',((r.f<.5)|(r.f>.78)).sum(),'rng<60',(r.rng<60).sum(),'spot_in minus spot',r.sp.abs().describe().round(1).to_dict())
print(r[r.same&((r.do.abs()>15)|(r.de.abs()>15))].round(1).to_string())
# edge_breakout gate
from gate import greek
E=[t for t in L if t['book']=='edge_breakout' and t['iv_in'] and t['spot_in']]; q=[]
for t in E:
    g,th=greek(t,t['spot_in']); q.append(.5*g*((t['edge_trig'] or t['edge_in'] or {}).get('v_min30') or np.nan)/abs(th))
q=np.array(q); print('edge_breakout',len(q),'ratio under .48:',(q<.48).sum(),'of known',np.isfinite(q).sum())
# futures_only against sigma etc; novol pairs; iv cap
o=pd.read_pickle('dom.pkl'); print('iv rise since onset at trades: max',o.ivr.max(),'95%',o.ivr.quantile(.95),'n',o.ivr.notna().sum())
for d in sorted({t['day'] for t in L}):
    p=f'D:/ApexOptions/data/paper/episodes_{d}.jsonl'
    if d=='2026-12-22': print(open(p).readline()[:900])
