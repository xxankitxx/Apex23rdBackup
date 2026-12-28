import pickle,numpy as np
X=pickle.load(open('ex.pkl','rb')); rows=[]
for d,D in X.items():
    L=sorted([(t['trigger_t'],k,t) for k,b in enumerate(('apex_edge','spot_orb45')) for t in D['books'].get(b,{}).get('trades',[])],key=lambda x:x[:2])
    free=0; last=None
    for tr,k,t in L:
        if d=='2026-12-24' : pass
        if tr<free: rows.append((d,('Pullback','Range')[k],t['time_in'],t['key'][-8:],t['ret_pct'],'blocked by',last[0],last[1]['key'][-8:],last[1]['ret_pct'],'left',round((free-tr)/60,1),'min',tr<last[1]['t_in']))
        else: free=t['t_out']; last=(('Pullback','Range')[k],t); rows.append((d,'TAKEN',t['ret_pct']))
b=[r for r in rows if r[1]!='TAKEN']; a=[r[2]-.51 for r in rows if r[1]=='TAKEN']
print('taken',len(a),'avg',np.mean(a).round(2),'lost',sum(x<=0 for x in a),'blocked',len(b)); [print(r) for r in b]
v=np.array([r[4]-.51 for r in b]); w=np.array([r[8]-.51 for r in b]); print('blocked made',v.mean().round(2),'lost',(v<=0).sum(),'; the holder made',w.mean().round(2))
