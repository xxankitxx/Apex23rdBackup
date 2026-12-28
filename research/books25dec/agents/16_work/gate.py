import pickle,math,os,numpy as np,pandas as pd
from scipy.stats import norm
T=[t for t in pickle.load(open('tr.pkl','rb')) if t['book'] in('apex_edge','edge_bracket_only','edge_gate_only','spot_dual_lvl')]
hm=lambda s:f"{9+int(s)//3600:02d}:{int(s)%3600//60:02d}:{int(s)%60:02d}"
def v30(x,end):
    # same bars as the engine: grid starts at end-1800
    a=max(900,end-1800); xs=x[a:end+1]; ok=~np.isnan(xs); p=xs[ok]; t=np.arange(a,end+1)[ok]; b=[];nx=end-1800
    for tt,pp in zip(t,p):
        if tt>=nx: b.append(pp); nx=tt+60
    d=np.diff(b); return float(np.mean(d*d)) if len(d)>=5 else np.nan
G={}
def greek(t,F):
    K=float(t['strike']); iv=(t['iv_in'] or np.nan)/100; exp=pd.Timestamp(t['expiry']+' 15:30').timestamp()-19800; ti=t['trigger_t'] or t['t_in']; Ty=max(exp-ti,60)/(365*86400)
    s=iv*math.sqrt(Ty); d1=(math.log(F/K)+s*s/2)/s; gam=norm.pdf(d1)/(F*s); th=-F*norm.pdf(d1)*iv/(2*math.sqrt(Ty)); return gam,th/365/375
C=(None,None); rows=[]
for t in T:
    if not os.path.exists(f"c/{t['day']}.npz") or not t['iv_in']: continue
    if C[0]!=t['day']:
        z=np.load(f"c/{t['day']}.npz"); C=(t['day'],(z['sp'],int(z['base'])))
    x,b=C[1]; i=int((t['trigger_t'] or t['t_in'])-b); F=t['spot_in'] or x[i]; g,th=greek(t,F); e=(t['edge_trig'] or t['edge_in'] or {}).get('v_min30')
    vs=[v30(x,j) for j in range(i-59,i+1,3)]
    rows.append(dict(day=t['day'],time=hm(i),i=i,book=t['book'],rr=t['rr'],k=t['strike'],ep=t['ep_type'],ev=e,tv=v30(x,i),ratio=.5*g*(e or np.nan)/abs(th),stored=t['gt_ratio'],rmin=.5*g*np.nanmin(vs)/abs(th),rmax=.5*g*np.nanmax(vs)/abs(th),ret=t['ret_pct']))
o=pd.DataFrame(rows); o.to_pickle('gate.pkl')
A=o[o.book=='apex_edge']; R=o[o.book=='edge_bracket_only'].copy()
R['taken']=[((A.day==r.day)&(A.rr==r.rr)&((A.i-r.i).abs()<=3)).any() for r in R.itertuples()]
print('engine v vs tape v ratio',(o.ev/o.tv).describe()); pd.set_option('display.width',200)
print('apex ratio',A.ratio.describe()); print('apex under .5',(A.ratio<.48).sum(),len(A)); print(R.groupby('taken').ratio.describe())
s=R[~R.taken]; print('bracket trades apex did not take, ratio>.52'); print(s[(s.ratio>.52)][['day','time','rr','k','ep','ev','tv','ratio','rmin','rmax','ret']].round(2).to_string())
q=R[R.day>='2026-10-28']; fl=(q.rmin<.5)&(q.rmax>=.5); print('decision depends on the second of the minute',fl.sum(),'of',len(q)); print(q[fl].groupby('taken').agg(n=('ret','size'),ret=('ret','mean'),win=('ret',lambda x:(x>.5).mean()))); print(q[fl][['day','time','rr','k','ep','ratio','rmin','rmax','taken','ret']].round(2).to_string())
