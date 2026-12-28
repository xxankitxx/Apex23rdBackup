import pickle,sys,json
from collections import Counter
d=pickle.load(open(sys.argv[1]+'/e.pkl','rb'))
for day,rows in d.items():
  for nm,sel in(('held',lambda r:r[2]),('flat',lambda r:not r[2])):
    R=[r for r in rows if sel(r) and not r[4] and r[6] and r[6][2].get('sell_value') is not None]
    z=[r[6][2] for r in R if r[6][2]['sell_value']==0]
    hid=[v for v in z if v['sell_value_moving'] or v['sell_value_fixed']]
    big=[v for v in hid if max(abs(v['sell_value_moving']),abs(v['sell_value_fixed']))>=10]
    st=[v for v in z if (v.get('sell_templates_stressed') or 0)>0]
    hot=[v for v in z if (v.get('sell_stressed_legs') or 0)>=2 and v.get('sell_order')==1]
    print(day,nm,'readings',len(R),'zero',len(z),'hidden disagreement',len(hid),'of size>=10',len(big),'| zero but >=1 structure losing',len(st),'| zero but 2+ short legs dearer in order',len(hot),'covering words',sum(v.get('sell_possible_covering')==1 for v in z))
    nz=[abs(r[6][2]['sell_value']) for r in R if r[6][2]['sell_value']];nz.sort();print('   nonzero size med/max',nz[len(nz)//2] if nz else None,nz[-1] if nz else None)
    G=[r for r in rows if sel(r) and not r[4]]
    for add in(2,4,6):
        print('   +%d covered would newly pass 75 (essential ok):'%add,sum(1 for r in G if r[3][4] and r[3][1]<75<=r[3][1]+add),'of',len(G),end='')
    print()
# raw chain polls
for f,day in(('f23','2026-12-23'),('f24','2026-12-24')):
    ch=[json.loads(l) for l in open(f'{sys.argv[1]}/{f}.jsonl') if l.startswith('["c"')]
    print(f,'polls',len(ch),'extra keys',list(ch[0][4])[:6]);res=Counter();o=[]
    for a,b in zip(ch,ch[1:]):
        if a[2]!=b[2]:continue
        k=[x for x in b[3] if x in a[3]]
        # 21 strikes with most OI near: middle by strikes
        near=[x for x in k if 24900<=float(x)<=25900]
        cc=sum(a[3][x][0]!=b[3][x][0] for x in near);pp=sum(a[3][x][1]!=b[3][x][1] for x in near)
        o.append((cc,pp,len(near)));res['both same' if cc+pp==0 else 'calls same' if cc==0 else 'puts same' if pp==0 else 'moved']+=1
    print(res,'gap s',sorted(round(b[1]-a[1]) for a,b in zip(ch,ch[1:]))[::50])
