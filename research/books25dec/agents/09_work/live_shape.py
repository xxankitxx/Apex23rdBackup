"""same questions on the taped trades, today's ladder re-run second by second (agent 02's leave)"""
import json,sys; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B; from lib import *
R=[r for r in json.load(open('a1.json')) if r['book']=='spot_orb45']; out=[]
for r in R:
    D=B.day(r['day']); J=json.load(open(f"D:/ApexOptions/data/paper/{r['day']}.json",encoding='utf-8'))['spot_orb45']['trades']; t=next(x for x in J if x['time_in']==r['tm'])
    k=D.ix[r['key']]; i=int(t['t_in']-D.base); e=t['entry']; d=t['dir']; b=D.bid[k][i:END+1]; L=D.ltp[k][i:END+1]; sp=D.spot[i:END+1]
    out.append(dict(day=r['day'],tm=r['tm'],K=r['K'],rr=r['rr'],d=d,e=e,ask=float(D.ask[k][i]),i=i,sin=t['spot_in'],H=t['orb']['or_hi'],L=t['orb']['or_lo'],lv=[q for q,_ in t['lv_ahead']],ret=r['ret'],why=r['why'],dte=r['dte'],bid=b,ltp=L,sp=sp,askp=D.ask[k][i:END+1]))
import pickle; pickle.dump(out,open('live.pkl','wb')); print(len(out))
