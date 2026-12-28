"""How often would each event have occurred? Counts only, no results: to see whether a question can be asked at all."""
from core import *
C=cohorts()
for nm,X in C.items():
    Y=[r for r in X if r['sr_in']]; n=dict(brk=0,stay=0,back60=0,back_any=0,passed=0,sup=0,res=0,sold_before=0); days={k:set() for k in n}; w=[]
    for r in Y:
        sec,b,a,q=inside(r); S=r['sr_in']['sup'][0][0] if r['sr_in'].get('sup') else None; Z=r['sr_in']['res'][0][0] if r['sr_in'].get('res') else None
        if len(sec)==0: continue
        def hit(k): n[k]+=1; days[k].add(r['day'])
        if S:
            hit('sup'); E=breaks(sec,b,a,S)
            if E:
                hit('brk')
                st=[e for e in E if ((e[1] or e[2])-e[0])>=60]; bk=[e for e in E if e[1] is not None and e[1]-e[0]<60]
                if st: hit('stay')
                if bk: hit('back60')
                if any(e[1] is not None for e in E): hit('back_any')
                if not st and not bk: hit('sold_before')
        if Z:
            hit('res')
            if (b>Z).any(): hit('passed')
        if Z: w.append((Z-r['entry_ask'])/r['entry_ask']*100)
    print(nm,'trades',len(X),'with levels',len(Y),{k:(v,len(days[k])) for k,v in n.items()})
    # question 3: one zone
    def zopt(r): return min(max(.004*r['entry'],.15),3)
    def zn(r): return min(max((r['s_sigma15'] or 6)/2,1.5),6) if r['s_sigma15'] else 3
    o=[bool(r['sr_in'] and r['sr_in'].get('res') and r['sr_in']['res'][0][0]-r['entry']<=zopt(r)) for r in X]; ny=[r['nroom'] is not None and r['nroom']<=zn(r) for r in X]; wl=[r['wall'] is not None and abs(r['wall'])<=zn(r) for r in X]
    print('   within one zone: option resistance',sum(o),'Nifty level',sum(ny),'OI wall',sum(wl),'any',sum(x or y or z for x,y,z in zip(o,ny,wl)),'| Nifty room under what +10 % needs',sum(r['nroom'] is not None and r['need10'] is not None and r['nroom']<r['need10'] for r in X),'| option room under 2.5 %',sum(bool(r['sr_in'] and r['sr_in'].get('res')) and r['sr_in']['room_up_pct']<2.5 for r in X))
