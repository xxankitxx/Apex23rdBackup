import pickle,numpy as np
o=pickle.load(open('sales.pkl','rb'))
fee=lambda q,v,buy:1.18*(20*(-(-q//1755))+.0003563*v)+v*(.00003 if buy else .0015)
print('day  in  sec | contract units | paid(basis) sold(basis) | rule exit bid | booked net | recomputed | last line: age of row, net, diff | held rows, with a figure % ')
for d,(T,rows) in o.items():
    for t in T:
        c=f"{int(t['strike'])}|{t['rr']}";q=t['qty'];mine=[r for r in rows if r[2][0]==t['key'] and abs(r[2][1]-t['t_in'])<1e-3]
        net=[r for r in mine if r[7] is not None and r[3]==c and r[4]==q]
        before=[r for r in net if r[8]<=t['t_out']]
        re=t['fill_exit']*q-fee(q,t['fill_exit']*q,False)-t['fill_entry']*q-t['buy_fee']
        L=before[-1] if before else None
        print(d[5:],t['time_in'],int(t['hold_s']),'|',c,q,'|',t['fill_entry'],t['fill_in'],t['fill_exit'],t['fill_out'],'|',t['exit'],t.get('exit_bid'),'|',t['net_rs'],round(re,2),
              '|',L and (round(t['t_out']-L[8],2),L[6],round(L[7]),round(L[7]-t['net_rs'])),'|',len(mine),round(100*len(net)/max(1,len(mine))), t['reason'][:28])
        if before:
            for back in (5,10,30):
                w=[r for r in before if t['t_out']-back<=r[8]]
                print('      last',back,'s: n',len(w),'line from',round(min(r[7] for r in w)) if w else None,'to',round(max(r[7] for r in w)) if w else None)
