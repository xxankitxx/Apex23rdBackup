import sys,json; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B,numpy as np
hm=lambda s:f"{9+int(s)//3600:02d}:{int(s)%3600//60:02d}:{int(s)%60:02d}"; sec=lambda t:(int(t[:2])-9)*3600+int(t[3:5])*60+int(t[6:8])
def go(d,t0,tgt):
    v=json.load(open(f'D:/ApexOptions/data/paper/{d}.json',encoding='utf-8'))['spot_orb45']['trades']; t=[x for x in v if x['time_in']==t0][0]; D=B.day(d); k=D.ix[t['key']]; e=t['entry']; i=sec(t0); pk=e; stop=10 if d>='2026-12-02' else 20
    print(d,t['strike'],t['rr'],e,'sold',t['time_out'],t['exit'],t['ret_pct'],[ (a,b) for a,b in t['lv_ahead']][:5])
    for j in range(i+1,21600):
        p=D.ltp[k,j]; pk=max(pk,p); r=(p/e-1)*100
        if D.spot[j]>=tgt: w='level'; break
        if r<=-stop: w='stop'; break
        if pk>=e*1.18 and p<=pk*.9: w='lock'; break
    else: w='15:00'
    print('   right level',tgt,'->',w,hm(j),round(float(p),2),round(float(r),1),'best',round(float((pk/e-1)*100),1))
go('2026-10-27','10:00:35',22800); go('2026-11-20','10:37:47',25600); go('2026-12-18','10:47:26',25800)
