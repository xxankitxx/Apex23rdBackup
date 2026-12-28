# share of page publications (every 0.5 s) at which the newest print's exchange stamp is AHEAD of the laptop clock -> trade age is null
import gzip,json
tok={}
A={}
want=None
try:
    for l in gzip.open('D:/ApexOptions/data/ticks/2026-12-24.p2.jsonl.gz','rt',encoding='utf-8',errors='replace'):
        if l.startswith('{"k":"reg"'):
            for d in json.loads(l)['d']:
                if d['key'] in('NIFTY|FUT',) or d['kind']=='opt' and d.get('week')==0 and d['strike'] in(25250,25300,25350) or d['kind']=='eq' and len(tok)<30:tok[d['token']]=d['key']
        elif l.startswith('{"k":"p"'):
            k=l[l.index('['):][2:].split('"',1)[0]
            if k in tok:
                x=json.loads(l);v=[y for y in x['d'] if isinstance(y,(int,float)) and 1.7e9<y<1.9e9]
                if v:A.setdefault(tok[k],[]).append((x['t']/1e9,v[-1]))
except (EOFError,OSError):pass
for k,a in A.items():
    out=[]
    for shift in(0,.95,1.96):
        i=0;n=bad=old=0;t=1798097000.
        while t<1798106400:
            while i<len(a) and a[i][0]<=t:i+=1
            if i and t-a[i-1][0]<3:
                n+=1;age=t+shift-a[i-1][1];bad+=age<0;old+=age>3
            t+=.5
        out.append((round(bad/max(n,1),2),round(old/max(n,1),2)))
    print(k,'n',n,'(ahead share, >3s share) now/half fixed/clock right',out)
