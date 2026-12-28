"""rows.pkl: one row per distinct trade x contract (step -2..2 this week, nw0/nw next week)"""
import sys,json,glob,os; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B,numpy as np,pandas as pd
from scipy.special import ndtr
R='D:/ApexOptions/data/'; out=[]
def price(F,K,T,s,cp):
    v=s*np.sqrt(T); d1=np.log(F/K)/v+v/2; return cp*(F*ndtr(cp*d1)-K*ndtr(cp*(d1-v))),cp*ndtr(cp*d1),F*np.exp(-d1*d1/2)/2.5066*np.sqrt(T)/100
def iv(p,F,K,T,cp):
    p,F,K,T=np.broadcast_arrays(*(np.asarray(x,float) for x in(p,F,K,T))); lo=np.full(p.shape,.01); hi=np.full(p.shape,3.)
    for _ in range(40):
        m=(lo+hi)/2; x=price(F,K,T,m,cp)[0]; up=x<p; lo=np.where(up,m,lo); hi=np.where(up,hi,m)
    return np.where((lo<.011)|(hi>2.99)|~np.isfinite(p),np.nan,(lo+hi)/2)
for day in B.days():
    f=R+f'research/fastlab/{day}.npz'
    if not os.path.exists(f): print('no fastlab',day); continue
    z=np.load(f); O=z['opt']; F=z['fwd']; K=list(z['K']); t0=int(z['t_open']); exp=str(z['expiry']); 
    nx=[np.load(p) for p in sorted(glob.glob(R+f'research/ds_v2/{day}*.npz'))]
    D=B.day(day); raw=json.load(open(R+f'paper/{day}.json',encoding='utf-8')); seen={}
    ed=pd.Timestamp(exp+' 15:30',tz='Asia/Kolkata').timestamp()
    for b,v in raw.items():
        if not isinstance(v,dict): continue
        for t in v.get('trades') or []:
            if not t.get('t_out') or t.get('ret_pct') is None or t['expiry']!=exp: continue
            k=(t['rr'],int(t['strike']),round(t['t_in'],2),round(t['t_out'],2))
            if k in seen: seen[k]['books'].append(b); continue
            seen[k]=dict(day=day,rr=t['rr'],K=k[1],t_in=t['t_in'],t_out=t['t_out'],time=t.get('time_in'),ret=t['ret_pct'],entry=t['entry'],exit=t['exit'],qty=t.get('qty'),reason=t.get('reason'),dl=t.get('delta_in'),fb=t.get('band_fallback'),dte=t.get('dte_in'),trig=t.get('trigger_t') or t['t_in'],qage=(t.get('fill_ev') or {}).get('print_age_s'),spot=t.get('spot_in'),books=[b])
    def nxt(T,rr,k,c):
        for q in nx:
            tt=q['t'] if 'tt' not in cache.get(id(q),{}) else cache[id(q)]['tt']
            cc=cache.setdefault(id(q),{}); 
            if not cc: cc.update(tt=q['t'],o=q['opt2'],a=q['age2'],s=list(q['strikes2'].astype(int)),e=str(q['expiry2']))
            i=np.searchsorted(cc['tt'],T,'right')-1
            if i<0 or T-cc['tt'][i]>5 or k not in cc['s']: continue
            n=cc['s'].index(k); r=0 if rr=='CE' else 1
            # layout check below decides the column order
            col=n*2+r if cc['o'].shape[1]>=2*len(cc['s']) and cc['o'].ndim==3 else None
            x=cc['o'][i,n,r]; return float(x[c]),float(cc['a'][i,n,r])
        return np.nan,np.nan
    cache={}
    for (rr,k,ti,to),r in seen.items():
        i,j=int(ti)-t0+2,int(to)-t0+2; ig=int(r['trig'])-t0
        if i<30 or j>=O.shape[0]-1 or j<i: continue
        c=0 if rr=='CE' else 1; sg=1 if c==0 else -1; cp=sg
        for s in range(-3,4):
            q=k-50*sg*s
            if q not in K: continue
            n=K.index(q); r[f'a{s}']=float(O[i,n,c,1]); r[f'b{s}']=float(O[i,n,c,0]); r[f'x{s}']=float(O[j,n,c,0]); r[f'xa{s}']=float(O[j,n,c,1]); r[f'ma{s}']=float(np.nanmean(O[ig,n,c]))
            r[f'nl{s}']=1.0
        r['F']=float(F[ig]); r['T']=(ed-r['trig'])/3.15576e7
        for s in (0,-1,1): 
            q=k-50*sg*s; r[f'na{s}'],r[f'nage{s}']=nxt(ti+2,rr,q,1); r[f'nb{s}'],_=nxt(ti+2,rr,q,0); r[f'nx{s}'],_=nxt(to+2,rr,q,0)
        p=D.ix.get(f'NIFTY|OPT|{exp}|{k}|{rr}')
        if p is not None:
            w=D.sec(ti); r['askq'],r['pxask'],r['pxbid'],r['age']=float(D.askq[p,w]),float(D.ask[p,w]),float(D.bid[p,w]),float(D.age[p,w]); r['bidq_out']=float(D.bidq[p,D.sec(to)]) if D.sec(to)<B.N else np.nan
        r['odd']=int(day[-2:])%2; r['exp']=day==exp; out.append(r)
    print(day,len(seen),flush=True)
d=pd.DataFrame(out)
for s in range(-3,4): 
    cp=np.where(d.rr=='CE',1,-1); kk=d.K-50*cp*s; d[f'iv{s}']=iv(d[f'ma{s}'],d.F,kk,d['T'],cp); _,dl,vg=price(d.F,kk,d['T'],d[f'iv{s}'],cp); d[f'd{s}']=np.abs(dl); d[f'vg{s}']=vg
d.to_pickle('rows.pkl'); print(len(d)); print((d.a0/d.pxask-1).abs().describe(),(d.d0-d.dl.abs()).describe()); print(d.filter(regex='^(a|na)').notna().mean())
