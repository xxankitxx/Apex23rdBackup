# resale of the whole position on the last full book before each buy: is every trade red at the moment it is bought?
import json
def fee(q,v,b): return 1.18*(20+v*.0003563)+v*(.00003 if b else .0015)
for d in ('23','24'):
    J=json.load(open(f'data/paper/2026-12-{d}.json',encoding='utf-8')); T=(J.get('books') or J)['conductor']['trades']
    R=[json.loads(l) for l in open(f'research/ui30/doc194/12_work/ladder_{d}.jsonl')]
    for i,t in enumerate(T):
        q=t['qty']; f=[r for r in R if r[0]==i and r[1]=='in' and len(r[4])==3 and r[3]<=t['t_in']][-1][4][2]
        left=q;tot=0
        for x in f:
            a=min(left,x[1]);tot+=a*x[0];left-=a
        print(d,t['time_in'],t['src'],t.get('src_book'),'short',left,'resale now',round(tot-fee(q,tot,0)-q*t['fill_entry']-t['buy_fee']))
