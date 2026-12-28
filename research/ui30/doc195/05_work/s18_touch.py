# Why were four of the eight purchases booked at the best offer instead of a walk through the visible offers? From the engine's own saved reason, text search only.
import os,re,ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import collections
for day in ('2026-12-23','2026-12-24'):
    s=open(f'D:/ApexOptions/data/paper/{day}.json',encoding='utf-8').read(); seen=collections.Counter()
    for m in re.finditer(r'"fill_in_why": ("(?:[^"\\]|\\.)*"|null)',s):
        a=s[max(0,m.start()-9000):m.end()+3000]; near=s[m.start()-3000:m.end()+1500]
        basis=re.findall(r'"fill_in": "(\w+)"',near); seen[(basis[-1] if basis else '?',m.group(1))]+=1
    print(day,len(s)//1000,'KB'); [print('  ',n,k) for k,n in seen.most_common(14)]
