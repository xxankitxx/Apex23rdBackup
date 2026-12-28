import csv,glob
out=[];n=0
h=lambda x:sum(int(a)*b for a,b in zip(x.split(':'),(3600,60,1)))
F=sorted(glob.glob('D:/ApexOptions/data/paper/trades_*.csv'))
for f in F:
    t=sorted((r for r in csv.DictReader(open(f,encoding='utf-8-sig')) if r.get('time_in') and r.get('time_out')),key=lambda r:h(r['time_in']))
    n+=len(t)
    for a,b in zip(t,t[1:]): out.append((h(b['time_in'])-h(a['time_out']),f[-14:-4],a['strike']+a['rr'],b['strike']+b['rr'],b['time_in']))
out.sort();print(len(F),'days',n,'trades',len(out),'pairs');print(*out[:15],sep='\n');print('<=1s',sum(x[0]<=1 for x in out),'<=5s',sum(x[0]<=5 for x in out))
