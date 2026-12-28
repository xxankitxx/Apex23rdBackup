"""Are the option levels I rebuilt for the two-year bench the same as the ones the engine froze live? Trades of 28 Oct to 6 Nov have both."""
import sys; sys.argv=['x','0','0']
src=open('b1_features.py',encoding='utf-8').read(); exec(src[:src.index('rows=[json.loads')])
import pickle
T=pickle.load(open('trades2.pkl','rb')); seen=set(); n=okS=okR=nR=nS=miss=0; ds=sorted(SD); q1same=q1n=0; ex=[]
for r in T:
    if not r['sr_in'] or not '2026-10-28'<=r['day']<='2026-11-13': continue
    k=(r['day'],r['key'],round(r['t_in'],1))
    if k in seen: continue
    seen.add(k); _,_,exp,K,rr=r['key'].split('|'); raw=bars(exp,float(K),rr,r['day'])
    if np.isfinite(raw[:,3]).sum()<30: miss+=1; continue
    h,m,s=map(int,r['time_in'].split(':')); i=(h*60+m-555)*60+s; sec=np.full(22501,np.nan); m0=i//60; sec[m0*60:i+1]=r['entry']
    pd_=[d for d in ds if d<r['day']][-1]; p=bars(exp,float(K),rr,pd_); w=np.isfinite(p[:,3]); prior=(float(np.nanmax(p[:,1])),float(np.nanmin(p[:,2])),float(p[w,3][-1])) if w.sum()>30 else None
    o=optlevels(raw,sec,i,prior,r['entry']); n+=1; tol=max(.15,.004*r['entry'])
    a=r['sr_in']['sup']; 
    if a: nS+=1; g=bool(o['sup']) and abs(o['sup'][0][0]-a[0][0])<=tol; okS+=g
    a2=r['sr_in']['res']
    if a2: nR+=1; g2=bool(o['res']) and abs(o['res'][0][0]-a2[0][0])<=tol; okR+=g2
    q1n+=1; q1same+=(bool(a2) and r['sr_in']['room_up_pct']<2.5)==(bool(o['res']) and o['room_up_pct']<2.5)
    if len(ex)<6 and a and not g: ex.append((k[0],r['time_in'],rr,K,r['entry'],a[:3],o['sup'][:3]))
print('trades with both',n,'without option bars',miss,'| nearest support the same (within one zone)',okS,'of',nS,'| nearest resistance',okR,'of',nR,'| same answer to question 1',q1same,'of',q1n)
for e in ex: print(e)
