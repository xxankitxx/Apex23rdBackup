import json,ast,collections as C,statistics as S
rows=[json.loads(l) for l in open('sim_8_3.jsonl')]; T=C.Counter(); per=[]; ev=[]; dayany=0
for r in rows:
    R={ast.literal_eval(k):v for k,v in r['R']}
    if R.get(('atm','seen'),0)<300: continue
    for k,v in R.items(): T[k]+=v
    a={(x[1],x[2]) for x in r['ev'] if x[0]==0}; per.append(len(a)); ev.append(len({(x[1],x[2]) for x in r['ev']}))
n=len(per); print('sessions with yesterday line for the at-the-money pair',n,'of',len(rows),rows[0]['d'],rows[-1]['d'])
for g in ('atm','oth'):
    s=T[g,'seen']; print(g,'side-minutes',s,{k:f"{100*T[g,k]/s:.2f}%" for k in ('15','15&5','done','done&fut','standing')})
print('any of the four pairs lit, either side: % of side-minutes',100*T['any','done']/T['any','min'])
print('distinct ATM confirmations a day: median',S.median(per),'mean',round(S.mean(per),2),'days with none',sum(x==0 for x in per))
print('any pair a day: median',S.median(ev),'mean',round(S.mean(ev),2),'days none',sum(x==0 for x in ev))
t=sum(v for k,v in T.items() if k[0]=='L'); print('lights 15m,fut,5m,1m:'); [print('  ',k[1:],f'{100*v/t:.1f}%') for k,v in sorted(T.items(),key=lambda z:-z[1]) if k[0]=='L']
