"""Do my outcomes at the real levels equal the document's, row by row? (a check of the machinery and of its counts)"""
from lib15 import *
import collections,glob
R={}; C=collections.Counter()
for f in sorted(glob.glob(H+'out/v1_*.npz')):
    z=np.load(f,allow_pickle=False); m=z['meta']; L=z['L']; k=z['keys']
    for a,b in zip(m,L):
        if a[9]!=0: continue                                                     # made-up levels
        R[(DAYS[int(a[0])],str(k[int(a[1])]),int(a[4]),int(a[5]))]=(a[6],int(b[2]) if np.isfinite(b[2]) else -1,b[1],int(a[7]),int(a[8]))
print('my rows',len(R))
code={'untouched':0,'held':1,'broke':2,'unresolved':3,'censored':-1}; src={'day':1,'swing':2,'opening':4,'prior':8}; lab=collections.Counter(); base={}
for r in csv.DictReader(open('D:/ApexOptions/docs/195E_FROZEN_OPTION_LEVEL_CONTACTS_25DEC.csv',encoding='utf-8-sig')):
    d=r['session']
    if d not in base: y,mo,da=map(int,d.split('-')); base[d]=calendar.timegm((y,mo,da,9,0,0))-19800
    k=(d,r['key'],int(float(r['level_epoch']))-base[d],1 if r['side']=='support' else -1); m=R.pop(k,None); C['document rows']+=1
    if m is None: C['missing here']+=1; continue
    C['same outcome']+=m[1]==code[r['outcome']]; C['other outcome']+=m[1]!=code[r['outcome']]; C['same distance']+=abs(m[0]-float(r['distance_w']))<.01
    C['doc '+r['outcome']]+=1; C['mine '+str(m[1])]+=1
    if r['contact_s'] and np.isfinite(m[2]): C['same contact second']+=int(m[2])==int(r['contact_s'])
    C['already through at contact']+=r['outcome']=='broke' and r['resolution_s']=='0'; C['resolved at contact']+=r['resolution_s']=='0'
    names=m[3]; lab[(r['source'],m[4])]+=1; C['more than one name']+=m[4]>1; C['other kind also true']+=bool(names&~(src[r['source']]|16)) and r['source']!='opening' or (r['source']=='opening' and bool(names&(1|2|8)))
print(dict(C)); print('left over',len(R)); print({str(k):v for k,v in sorted(lab.items())})
