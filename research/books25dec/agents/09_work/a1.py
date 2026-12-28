import sys,json; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B,numpy as np
END=21600; rows=[]
for day in B.days():
    J=json.load(open(f'D:/ApexOptions/data/paper/{day}.json',encoding='utf-8')); D=B.day(day); sp=D.spot
    for bk in('spot_orb45','spot_orb45_r002','spot_orb45_r003','spot_orb45_r005'):
        for t in (J.get(bk) or {}).get('trades',[]):
            k=D.ix.get(t['key']); 
            if k is None: print('nokey',day,bk,t['key']); continue
            i,j=int(t['t_in']-D.base),int(t['t_out']-D.base); d=t['dir']; e=t['entry']; b=D.bid[k]; L=D.ltp[k]
            s=b[i:j+1]; p=int(np.nanargmax(s)); pk=(s[p]/e-1)*100
            tg=next(((q,n) for q,n in (t.get('lv_ahead') or []) if (q-t['spot_in'])*d>=15),None)
            a=b[j:END+1] if j<END else b[j:j+1]; ab=(np.nanmax(a)/e-1)*100; al=(np.nanmin(a)/e-1)*100; ae=(a[-1]/e-1)*100
            q=[(np.argmax(s>=e*(1+x/100)) if (s>=e*(1+x/100)).any() else -1) for x in(5,10,18)]
            rows.append(dict(day=day,book=bk,tm=t['time_in'],rr=t['rr'],K=t['strike'],dte=t['dte_in'],e=e,out=t['time_out'],ret=t['ret_pct'],pk=pk,pkmin=p/60,hold=(j-i)/60,why=t['reason'],lv=tg and round((tg[0]-t['spot_in'])*d,1),lvn=tg and tg[1],nbest=float(np.nanmax((sp[i:j+1]-t['spot_in'])*d)),nend=float((sp[j]-t['spot_in'])*d),stopd=float((t['spot_in']-t['orb']['stop'])*d),q=[int(x) for x in q],low_after=[float((np.nanmin(s[x:])/e-1)*100) if x>=0 else None for x in q],ab=ab,al=al,ae=ae,i=i,j=j,key=t['key'],stale=t.get('stale_exit')))
json.dump(rows,open('a1.json','w'),default=float)
for r in rows:
    if r['book']=='spot_orb45': print(r['day'][5:],r['tm'],int(r['K']),r['rr'],'d%d'%r['dte'],'%.1f'%r['e'],'ret %+.1f pk %+.1f@%.0fm hold %.0f'%(r['ret'],r['pk'],r['pkmin'],r['hold']),'| lv',r['lv'],r['lvn'],'N best %.0f end %.0f farstop %.0f'%(r['nbest'],r['nend'],r['stopd']),'| aft max %+.0f min %+.0f 15:00 %+.0f'%(r['ab'],r['al'],r['ae']),'|',r['why'][:60],'STALE' if r['stale'] else '')
