import pickle,os,numpy as np,pandas as pd,sys
hm=lambda s:f"{9+int(s)//3600:02d}:{int(s)%3600//60:02d}:{int(s)%60:02d}"
L=pickle.load(open('tr.pkl','rb')); F=[t for t in L if t['book']=='t28_fwd' and t['pb']]; G={(t['day'],t['rr']) for t in L if t['book']=='t28_gap'}
q=[]
for t in F:
    if not os.path.exists(f"c/{t['day']}.npz"): continue
    z=np.load(f"c/{t['day']}.npz"); i=int((t['trigger_t'] or t['t_in'])-int(z['base'])); p=t['pb']; d=p['d']; to=int(z['tl' if d>0 else 'th'][i])
    f=(z['ext'][i]-z['sp'][i])*z['d'][i]/z['rng'][i]
    q.append((t['day'],hm(i),t['rr'],p['origin'],round(float(z['org'][i]),1),hm(to),z['d'][i]==d,round(p['f'],2),round(float(f),2),t['ret_pct'],to<960))
o=pd.DataFrame(q,columns='day time rr org nifty_org at same f nifty_f ret open1'.split()); o['off']=(o.org-o.nifty_org).abs()
x=o[o.same&(o.off>12)]; print(x.to_string()); e=o[o.same&o.open1]; print('impulse began in the first minute',len(e),'days',e.day.nunique(),'origin off >12',(e.off>12).sum(),'days',e[e.off>12].day.nunique(),'ret',e[e.off>12].ret.mean()); l=o[o.same&~o.open1]; print('later impulses',len(l),'off>12',(l.off>12).sum())
# leaked OTM / expiry delta; near-expiry gate counts
