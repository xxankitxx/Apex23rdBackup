"""Level facts known at the purchase, for every extracted trade. Results are never read or printed here."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import pickle,json,numpy as np,glob
R='D:/ApexOptions/'; W=R+'research/ui30/doc195/20_work/'
T=pickle.load(open(W+'trades.pkl','rb')); dl=json.load(open(R+'data/learning/day_levels.json'))
days=sorted(os.path.basename(p)[:10] for p in glob.glob(R+'research/books25dec/px/2026-*.npz')); S={}; prev={'2026-10-19':dl['2026-10-16']}
for i,d in enumerate(days):
    z=np.load(R+f'research/books25dec/px/{d}.npz'); k=[str(x) for x in z['keys']]; j=k.index('NIFTY|SPOT'); a=z['a'][j,:,0].astype(float).copy(); base=int(z['base']); a[a<=0]=np.nan; S[d]=(a,base)
    c=a[900:900+22500]; c=c[np.isfinite(c)]
    own=dict(hi=float(c.max()),lo=float(c.min()),close=float(c[-1]))
    if i+1<len(days): prev[days[i+1]]=own
    e=dl.get(d)
    if e and max(abs(own[q]-e[q]) for q in own)>1: print(d,'own',{q:round(v,1) for q,v in own.items()},'engine',e)
pickle.dump((S,prev),open(W+'spot.pkl','wb'))
miss=0
for r in T:
    a,b=S[r['day']]; i=int(r['t_in'])-b; s=r['spot_in'] or a[i]; d=1 if r['rr']=='CE' else -1; seg=a[900:i]; seg=seg[np.isfinite(seg)]
    r['sp']=float(s); r['d']=d; hi,lo=(seg.max(),seg.min()) if len(seg) else (s,s); r['hi'],r['lo']=float(hi),float(lo); p=prev[r['day']]; r['pd']=p
    L={'day extreme':hi if d>0 else lo,'prev high':p['hi'],'prev low':p['lo'],'prev close':p['close']}
    ah={k:(v-s)*d for k,v in L.items()}; r['ahead']=ah
    pos={k:v for k,v in ah.items() if v>0}; r['nroom']=min(pos.values()) if pos else None; r['nlev']=min(pos,key=pos.get) if pos else None
    r['need10']=.10*r['entry']/abs(r['delta_in']) if r['delta_in'] else None
    w=r['e_wall_up'] if d>0 else r['e_wall_dn']; r['wall']=w
pickle.dump(T,open(W+'trades2.pkl','wb'))
def q(v): v=np.array([x for x in v if x is not None and np.isfinite(x)]); return f"n {len(v)} "+' '.join('%g'%round(x,2) for x in np.percentile(v,[5,10,25,50,75,90,95])) if len(v) else 'none'
seen=set(); U=[]
for r in T:
    k=(r['day'],r['key'],round(r['t_in'],1),round((r['t_out'] or r['t_in']+r['hold_s']),1))
    if k in seen: continue
    seen.add(k); U.append(r)
print('different trades',len(U))
for nm,X in (('Pullback',[r for r in T if r['book']=='apex_edge']),('Opening range',[r for r in T if r['book']=='spot_orb45']),('Account',[r for r in T if r['acct']]),('all different',U)):
    print('=====',nm,len(X)); Y=[r for r in X if r['sr_in']]
    print('option room up %',q([r['sr_in'].get('room_up_pct') for r in Y]),'| no resistance recorded',sum(not r['sr_in'].get('res') for r in Y)); print('option room down %',q([r['sr_in'].get('room_dn_pct') for r in Y]),'| none',sum(not r['sr_in'].get('sup') for r in Y))
    print('rupees to nearest resistance',q([r['sr_in']['res'][0][0]-r['entry'] for r in Y if r['sr_in'].get('res')]))
    print('Nifty room to nearest level ahead (points)',q([r['nroom'] for r in X]),'| none ahead',sum(r['nroom'] is None for r in X))
    from collections import Counter
    print('which',Counter(r['nlev'] for r in X)); print('room / points needed for +10 %',q([r['nroom']/r['need10'] for r in X if r['nroom'] is not None and r['need10']])); print('points needed for +10 %',q([r['need10'] for r in X]))
    print('OI wall ahead (points)',q([r['wall'] for r in X]),'| none',sum(r['wall'] is None for r in X)); print('sigma15',q([r['s_sigma15'] for r in X]))
    print('premium',q([r['entry'] for r in X]))
