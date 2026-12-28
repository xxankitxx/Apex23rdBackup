import json
j=json.load(open('D:/ApexOptions/data/paper/2026-12-24.json',encoding='utf-8'))
for b in('c20_9y','t28_fill','conductor','conductor_pf'):
    t=j[b]['trades'][-1]; print(b,{k:(v if len(str(v))<160 else str(v)[:60]+'..') for k,v in t.items() if k not in('weather','advisors','conviction','signal')},'\n')
