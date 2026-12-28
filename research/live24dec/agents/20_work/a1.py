"""Light checks on today's own files: trades held through cut, council clock exits, live legs, charges."""
import json,glob
R='D:/ApexOptions/data/paper/'
d=json.load(open(R+'2026-12-24.json',encoding='utf8'))
A,B=1798095808,1798096833
print('books',len(d))
h=[(b,t) for b,v in d.items() if isinstance(v,dict) for t in v.get('trades',[]) if t['t_in']<=A and t['t_out']>=B-1]
print('held through cut',len(h),'gap flags',{str(k):sum(1 for _,t in h if t.get('gap')==k) for k in(True,False,None)})
print('books of apex accounts among them',[b for b,_ in h if b.startswith(('conductor','trial'))])
n=[(b,t) for b,v in d.items() if isinstance(v,dict) for t in v.get('trades',[]) if t['t_in']>=B]
print('entries after 12:50:33',len(n),'exits after',sum(t['t_out']>=B for b,v in d.items() if isinstance(v,dict) for t in v.get('trades',[])),'all trades',sum(len(v.get('trades',[])) for v in d.values() if isinstance(v,dict)))
sess=d.get('conductor',{}).get('trades',[])
for t in sess:
    q=t['qty'];x=t
    print(t['time_in'],t['time_out'],t.get('src') or t.get('book'),t['key'].split('|')[-2:],q,'fill',t.get('fill_entry'),t.get('fill_exit'),t.get('fill_in'),t.get('fill_out'),'src',t['entry'],t['exit'],'net',t.get('net_rs'),'ret%',round(100*t['net_rs']/(t['fill_entry']*q),2),'srcret',t['ret_pct'],'fees',t['fees_rs'],'delay',t.get('fill_delay_s'),t.get('exit_fill_delay_s'),t['reason'])
for b in('c20_9y','ts_c20_9y','apex_edge','spot_orb45'):
    print(b,d[b]['capital'],[(t['time_in'],t['time_out'],t['entry'],t['exit'],t['ret_pct'],t['reason'][:30]) for t in d[b]['trades']])
