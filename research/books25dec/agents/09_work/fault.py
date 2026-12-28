import json,sys,numpy as np; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B
LV=json.load(open('D:/ApexOptions/data/learning/day_levels.json')); k=sorted(LV); X=[r for r in json.load(open('a1.json')) if r['book']=='spot_orb45']
print('saved prior day levels v tape 09:15-15:30 (days off by over 3 points)')
real={}
for d in B.days():
    s=B.day(d).spot; w=s[900:23401]; real[d]=(np.nanmax(w),np.nanmin(w))
    if d in LV and (abs(LV[d]['hi']-real[d][0])>3 or abs(LV[d]['lo']-real[d][1])>3): print(d,LV[d],'tape to 15:30 %.1f %.1f'%real[d])
print('trades whose target was yesterday level:')
for r in X:
    if r['lvn'] and r['lvn'].startswith('PD'):
        p=[q for q in k if q<r['day']][-1]; print(r['day'],r['tm'],r['lvn'],p,LV[p],'tape',real.get(p),'ret %.1f'%r['ret'])
print('exit: trigger price, fill price, wait, bid at fill')
for d in B.days():
    J=json.load(open(f'D:/ApexOptions/data/paper/{d}.json',encoding='utf-8')); D=B.day(d)
    for t in (J.get('spot_orb45') or {}).get('trades',[]):
        j=int(t['t_out']-D.base); K=D.ix[t['key']]; tp=t.get('exit_trigger_px') or 0
        print(d,t['time_out'],t['reason'][:32],'trig',tp,'fill',t['exit'],'wait',t.get('exit_fill_delay_s'),'bid',D.bid[K][j],D.bid[K][min(j+1,24000)],'slip %.1f%%'%(100*(t['exit']/tp-1) if tp else 0), 'spot',round(float(D.spot[j]),1),'stop',t.get('stop_spot'),'tgt',t.get('target_spot'),'stale' if t.get('stale_exit') else '')
