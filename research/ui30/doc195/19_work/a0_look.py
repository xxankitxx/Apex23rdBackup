from hdr import *
D=strike_days(); P=px_days(); print(len(D),'break-log days',D[0],D[-1],'|',len(P),'price days')
tot=0; keys=collections.Counter(); dirs=collections.Counter(); lab=collections.Counter()
rows=[]
for d in D:
    b=breaks(d); tot+=len(b)
    with np.load(PX+d+'.npz') as z: ks=set(map(str,z['keys']))
    bk={x['key'] for x in b}; inn=sum(x['key'] in ks for x in b)
    for x in b: dirs[x['dir'],x['kind']]+=1; lab[x['label']]+=1
    rows.append((d,len(b),len(bk),len(ks)-1,len(bk&ks),inn))
print('events',tot,dirs,lab)
for r in rows: print(*r)
print('share of events with prices',sum(r[5] for r in rows)/tot)
x=breaks(D[-1])[2000]; print(x)
