import json,re
for d in ('2026-12-23','2026-12-24'):
    pa=None;g=0;gs=0;hg=0;ld=None;same=0;blk=[];b=0
    six=[];last=None;pks=0
    for l in open(f'D:/ApexOptions/data/evidence/{d}.jsonl',encoding='utf8'):
        m=re.match(r'\{"at":([\d.]+)',l)
        if not m: continue
        t=float(m[1])
        if pa and t-pa>4.5: g+=1;gs+=t-pa;hg+='"trade":[' in l
        pa=t
        h='"trade":[' in l
        i=l.find('"reading":['); r=l[i+11:l.find(']',i)].split(',')
        if h: six.append((t,None if r[2]=='null' else float(r[2])))
    ch=[abs(a[1]-b[1]) for a,b in zip(six,six[1:]) if a[1] is not None and b[1] is not None and b[0]-a[0]<3]
    v=[x[1] for x in six if x[1] is not None]
    print(d,'gaps over 4.5s',g,'seconds',round(gs),'while held',hg,'| held score range',round(min(v),1),round(max(v),1),'share within +-20',round(sum(abs(x)<20 for x in v)/len(v),3),'jumps>=5/s',sum(c>=5 for c in ch),'of',len(ch))
