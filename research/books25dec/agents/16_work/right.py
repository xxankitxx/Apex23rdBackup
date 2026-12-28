import sys,pickle,numpy as np,pandas as pd; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B
hm=lambda s:f"{9+int(s)//3600:02d}:{int(s)%3600//60:02d}:{int(s)%60:02d}"
T=[t for t in pickle.load(open('tr.pkl','rb')) if t['book']=='apex_edge']; exp={t['day']:t['expiry'] for t in pickle.load(open('tr.pkl','rb'))}
def run(D,k,i):
    e=D.ask[k,i+1]
    for j in range(i+2,i+1802):
        r=(D.bid[k,j]/e-1)*100
        if r>=20 or r<=-10: return round(float(r)-.3,1),hm(j)
    return round(float(r)-.3,1),hm(j)
for day in('2026-11-25','2026-12-04','2026-12-10','2026-12-14','2026-12-18'):
    z=dict(np.load(f'c/{day}.npz')); D=B.day(day); b=int(z['base']); n=len(z['sp']); I=np.arange(n)
    with np.errstate(all='ignore'):
        f=(z['ext']-z['sp'])*z['d']/z['rng']; fm=(z['ext']-z['pbx'])*z['d']/z['rng']; ok=(z['d']!=0)&(z['rng']>=60)&(I-z['et']>=30)&(fm<=.8)&(f>=.5)&(f<=.78)&~z['ro']
    done=None; print('==',day,'recorded live-type:',[(hm(t['trigger_t']-b),t['rr'],int(t['strike']),t['ret_pct']) for t in T if t['day']==day and t['trigger_t']-b<6600]); busy=0
    for i in range(1500,6600):
        if ok[i] and i>=busy and (z['d'][i],z['et'][i])!=done:
            done=(z['d'][i],z['et'][i]); c=z['d'][i]>0; s=z['sp'][i]; K=[int(k.split('|')[3]) for k in D.keys if k.endswith('CE' if c else 'PE') and exp[day] in k and (s-int(k.split('|')[3]))*(1 if c else -1)>0]
            if not K: print('  right',hm(i),'CE' if c else 'PE','no price kept'); continue
            K=max(K) if c else min(K); r=run(D,D.ix[f"NIFTY|OPT|{exp[day]}|{K}|{'CE' if c else 'PE'}"],i); busy=(int(r[1][:2])-9)*3600+int(r[1][3:5])*60+int(r[1][6:]); print('  right',hm(i),'CE' if c else 'PE',K,'spot',round(float(s),1),'origin',round(float(z['org'][i]),1),'ext',round(float(z['ext'][i]),1),'depth',round(float(f[i]),2),'->',r)
