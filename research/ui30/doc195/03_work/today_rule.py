"""Agent 03. The same record with TODAY'S 10 % stop applied to the Opening range trades taken before it existed (it runs live from 2 Dec 2026).
A trade whose last price had touched 10 % under the price paid before its recorded sale is counted as closed there, at that second's bid. Nothing else changes.
This restates old trades under the rule in force; it tests no new selling rule."""
from record import *
import csv,json
ch=[]
for t in L:
    if t.book!='spot_orb45' or t.day>'2026-12-01': continue
    k=np.where(t.inside&(t.age==0)&(t.last>0)&(t.last<=.9*t.paid))[0]
    if not len(k): continue
    i=k[0]; b=t.bid[i] if t.bid[i]>0 else t.last[i]; old=100*t.net/t.cost
    t.to=t.at[i]+t.ti; t.sold=b; t.net=(b-t.paid)*t.q-t.buyfee-leg(b,t.q,t.day,False); keep=t.t<t.at[i]; t.t,t.b,t.mark,t.full,t.j=t.t[keep],t.b[keep],t.mark[keep],t.full[keep],t.j[keep]
    ch.append((t.day,t.m['time_in'],round(float(t.at[i])),round(old,1),round(100*t.net/t.cost,1)))
if __name__=='__main__':
    print('Opening range trades now stopped at 10 %:',len(ch),'of them had won',sum(o>0 for *_,o,_ in ch)); [print('  ',c) for c in ch]
    x=[t for t in L if ok(t)]; print('all',len(x),'won',sum(t.net>0 for t in x),'average',round(np.mean([100*t.net/t.cost for t in x]),2))
    out=table('TODAY\'S RULES, both books',ok)
    if 0: table('Pullback alone',lambda t:ok(t) and t.book=='apex_edge'); table('Opening range alone',lambda t:ok(t) and t.book=='spot_orb45')
    E={}
    for r in csv.DictReader(open('hist_marks.csv')):
        for h in(30,60,120):
            if r[f'v{h}']!='':
                c=cell(float(r[f'v{h}'])); y=float(r['net'])>0
                for k in((h,c),(h,'red')) if c!='not red' else ((h,c),): e=E.setdefault(k,[0,0]); e[0]+=1; e[1]+=y
    J=[]
    for (h,c),(w,n,r,a,ar) in out.items():
        if c=='all': continue
        n,w=int(n),int(w); J.append(dict(seconds=h,below_paid_pct=c,trades=n,lost=n-w,won=w,days=r[4],won_pct=round(100*w/n,1),range95=[round(float(r[0])),round(float(r[1]))],range90=[round(float(r[2])),round(float(r[3]))],average_result_pct=round(float(a),2),average_range95=[round(float(ar[0]),1),round(float(ar[1]),1)],show=bool(n>=25 and r[4]>=15),earlier_471_sessions=dict(trades=E[h,c][0],won=int(E[h,c][1]))))
    json.dump(dict(made='2026-12-25',books=['apex_edge','spot_orb45'],first='2026-10-23',last='2026-12-24',sessions=43,rule='net if sold at the best bid, after both charges, % of the price paid; Opening range before 2 Dec restated with today\'s 10 % stop',smallest='25 different trades on 15 days',cells=J),open(H+'red_start_record.json','w'),indent=1)
