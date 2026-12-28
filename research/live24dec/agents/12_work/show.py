import json,re
T=json.load(open('trades.json')); x=T[-1]
print({k:(v if not isinstance(v,(dict,list)) else '..') for k,v in x.items()})
T.sort(key=lambda t:t.get('ret_pct',t.get('ret',0)))
for t in T:
    r=t.get('ret_pct',t.get('ret'))
    print(t['day'],t['time_in'],t.get('time_out'),t['key'].split('|')[2][5:],int(t['strike']),t['rr'],t['entry'],t.get('exit'),r,'net',t.get('net_rs'),'pk',t.get('best_prem') and round(100*(t['best_prem']/t['entry']-1),1),t.get('reason'),'dte',t.get('dte_in'),t.get('regime'),'fut',t['fut_in'],'why',t['why'][8:60])
