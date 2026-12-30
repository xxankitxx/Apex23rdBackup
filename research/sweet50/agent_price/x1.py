import sys; sys.path.insert(0,'.'); from bench import *
P=load(); print(len(P['days']), sum(len(P['data'][d]['rows']) for d in P['days']))
d=P['days'][0]; r=P['data'][d]['rows'][0]; print(r); print(P['data'][d]['facts'], len(P['data'][d]['spot']), P['data'][d]['spot'][:5], P['data'][d]['straddle'][:20])
for d in P['days']:
    D=P['data'][d]; s=D['spot']; st=D['straddle']; print(d,D['facts'],len(D['rows']),len(s),'nan',int(np.isnan(s).sum()),int(np.isnan(st).sum()),'rng',round(np.nanmax(s)-np.nanmin(s)),'net',round(s[~np.isnan(s)][-1]-s[~np.isnan(s)][0]),'first15',round(np.nanmax(s[:15])-np.nanmin(s[:15])) if (~np.isnan(s[:15])).any() else None, 'str',np.nanmean(st[5:10]) if (~np.isnan(st[5:10])).any() else None)
B={}
for h,d in enumerate(P['days']):
    for r in P['data'][d]['rows']: B.setdefault(r[1],[]).append((h,[float(x) for x in r[3]]))
Z=[]
for b,v in B.items():
    a=np.array([x[1] for x in v]); h=np.array([x[0] for x in v]);Z.append((a[:,0].mean(),b,len(v),(a[:,0]>0).mean(),len(set(h)),a[h<15,0].mean() if (h<15).any() else 0,a[h>=15,0].mean() if (h>=15).any() else 0,(a[:,EI['sell +5']]>0).mean(),a[:,EI['sell +5']].mean(),a[:,EI['sell +10']].mean()))
for z in sorted(Z,reverse=True): print('%+6.2f %-22s n%4d win%.2f days%2d h %+.2f %+.2f | s5 win%.2f %+.2f s10 %+.2f'%z)
A=np.array([x[1] for v in B.values() for x in v])
for i,e in enumerate(EXITS): print(e,'%.2f win %.2f'%(A[:,i].mean(),(A[:,i]>0).mean()))
