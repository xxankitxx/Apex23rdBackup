"""Paused seconds (03 v 04), to 15:30 and to 15:45; and docs/189 1.1 on the live opening-range trades."""
import json,datetime as dt,pickle,os,numpy as np
z=lambda h,m:dt.datetime(2026,12,24,h,m).timestamp();r=[]
for l in open('D:/ApexOptions/data/evidence/2026-12-24.jsonl',encoding='utf8'):
    i=l.find('"halted":');a=float(l[l.find('"at":')+5:l.find(',')]) if '"at":' in l[:10] else None
    if a is None or i<0:continue
    try:g=json.loads(l).get('guard')
    except Exception:continue
    r.append((a,l[i+9:i+13]=='true',bool(g)))
r.sort()
for lab,x,y in(('12:51-15:30',z(12,51),z(15,30)),('12:51-15:45',z(12,51),z(15,45)),('09:15-12:33',z(9,15),z(12,33))):
    q=[k for k in r if x<=k[0]<=y];sec=lambda f:sum(min(b[0]-a[0],5) for a,b in zip(q,q[1:]) if f(a));print(lab,'rows',len(q),'paused s, no reason',round(sec(lambda k:k[1] and not k[2])),'paused with reason',round(sec(lambda k:k[1] and k[2])),'paused rows',sum(k[1] for k in q))
W='D:/ApexOptions/research/live24dec/agents/14_work/';R=[r for f in('rows0','rows1') for r in pickle.load(open(W+f+'.pkl','rb')) if r['book']=='spot_orb45'];o=[];miss=0
for t in R:
    f=f"D:/ApexOptions/research/reprice7dec/out/spot_{t['day']}.npz";g=f"D:/ApexOptions/research/itm5dec/out/opt_{t['day']}.npz"
    if not(os.path.exists(f) and os.path.exists(g)):miss+=1;continue
    s=np.load(f)['spot'];t0=float(np.load(g,allow_pickle=True)['t_open']);i=int(t['t_in']-t0);v=s[np.isfinite(s)&(s>0)][0];w=s[max(0,i-5):i+1];w=w[np.isfinite(w)&(w>0)]
    if len(w):o.append((100*(w[-1]/v-1)*(1 if t['rr']=='CE' else -1),100*(t['exit']/t['entry']-1)-.51,t['day']))
print('live opening range trades',len(o),'no tape file',miss)
for a,b in((-9,.4),(.4,.5),(.5,9),(.6,9)):
    x=[k[1] for k in o if a<=k[0]<b];print('moved %s to %s: %d trades %d lost mean %+.2f'%(a,b,len(x),sum(v<=0 for v in x),np.mean(x) if x else 0),[(k[2][5:],round(k[0],2),round(k[1],1)) for k in o if a<=k[0]<b] if a>=.4 else '')
