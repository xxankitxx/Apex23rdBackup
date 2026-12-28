"""Step 2: my own path of every account trade from the one-second price archive, written from the DESCRIPTION in document 195.
Marks: best bid for all units less the charges of both legs. A mark counts only on a second with a new packet (age 0).
Writes paths.json (one row a trade) in this folder. Reads only."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,math,time
import numpy as np
R='D:/ApexOptions/'; H=R+'research/ui30/doc195/04_work/'
acc=json.load(open(H+'acct.json'))
def fee(q,v,buy,day):                      # apex/engine/summit_entry.fees, apex/config.slices
    sl=-(-int(q)//(3510 if day<'2026-11-02' else 1755))
    return 1.18*(20*sl+v*.0003563)+v*(.00003 if buy else .0015)
rows=[]; t0=time.time()
for day in sorted(acc):
    tr=acc[day]['trades']
    if not tr: continue
    z=np.load(R+f'research/books25dec/px/{day}.npz',allow_pickle=False)
    names=[str(x) for x in z['keys']]; ix={k:i for i,k in enumerate(names)}; base=int(z['base'])
    A=z['a']; AG=z['age']
    for n,t in enumerate(tr,1):
        q=int(t['qty']); true=bool(t.get('true_fill'))
        paid=float(t['fill_entry'] if true else t['entry']); sold=float(t['fill_exit'] if true else t['exit'])
        ti=float(t['t_in']); to=float(t['t_out']) if t.get('t_out') else ti+float(t['hold_s'])
        fb=fee(q,paid*q,True,day); fs=fee(q,sold*q,False,day)
        out=float(t['net_rs']) if true else (sold-paid)*q-fb-fs
        r=dict(day=day,n=n,src=t.get('src') or acc[day]['pick'],key=t['key'],time_in=t['time_in'],time_out=t.get('time_out'),hold=to-ti,qty=q,paid=paid,sold=sold,
               entry=float(t['entry']),exit=float(t['exit']),out=round(out,2),rule_rs=round(float(t['pnl_rs']),2),fees=round(fb+fs,2),true=true,gap=bool(t.get('gap')),reason=t.get('reason'),
               stored_out=bool(t.get('t_out')),lock_armed=t.get('lock_armed'),lock_floor=t.get('lock_floor'),best_prem=t.get('best_prem'),peak_pts=t.get('peak_pts'),
               efk=t.get('earned_floor_kind'),efp=t.get('earned_floor_pct'))
        a=np.round(A[ix[t['key']]].astype(float),2); ag=AG[ix[t['key']]]
        last,bid,bq,ask,aq=a.T
        i=math.floor(ti)-base; j=math.floor(to)-base
        s=np.arange(i+1,j)
        with np.errstate(invalid='ignore'):
            ok=(ag[s]==0)&np.isfinite(bid[s])&np.isfinite(ask[s])&np.isfinite(bq[s])&np.isfinite(aq[s])&(bid[s]>0)&(ask[s]>=bid[s])&(bq[s]>0)&(aq[s]>0)&(ask[s]<=1.05*bid[s])
        s2=s[ok]; r.update(interior=len(s),seen=len(s2))
        r['near']=abs(100*(last[i]/paid-1)) if np.isfinite(last[i]) else None
        if len(s2):
            b=bid[s2]; net=(b-paid)*q-fb-np.array([fee(q,x*q,False,day) for x in b]); gross=100*(b/paid-1); sized=bq[s2]>=q
            when=s2+1+base-ti
            edges=np.r_[i,s2,j]; gap=int(np.diff(edges).max())-1
            k=int(net.argmax())
            r.update(first_s=float(when[0]),long_gap=gap,first_net=round(float(net[0]),2),best_net=round(float(net[k]),2),best_net_s=float(when[k]),best_bid=float(b.max()),hi=float(gross.max()),lo=float(gross.min()),
                     worst_net=round(float(net.min()),2),n_sized=int(sized.sum()))
            if sized.any():
                kk=np.where(sized)[0]; m=kk[int(net[kk].argmax())]
                r.update(best_sized=round(float(net[m]),2),best_sized_s=float(when[m]),hi_sized=float(gross[kk].max()))
            r['pos_seconds']=int((net>0).sum()); r['pos_sized_seconds']=int(((net>0)&sized).sum())
            # the last eligible mark before the sale second
            r['last_net']=round(float(net[-1]),2)
        r['ok']=bool(len(s2) and not r['gap'] and r['near'] is not None and r['near']<=1 and len(s2)/len(s)>=.8 and r['long_gap']<=10 and r['first_s']<=5)
        rows.append(r)
    del A,AG,z
    if time.time()-t0>55: print('slow, at',day)
json.dump(rows,open(H+'paths.json','w'))
print(len(rows),'trades, usable',sum(r['ok'] for r in rows),round(time.time()-t0,1),'s')
