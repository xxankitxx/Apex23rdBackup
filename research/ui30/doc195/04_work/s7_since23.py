"""Step 7: every trade of every account since 23 Dec that ever had a floor or lock, and how it ended after charges.
Also every book of those two days (result at the offer and the bid, charges off). Reads only."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,sys
R='D:/ApexOptions/'; H=R+'research/ui30/doc195/04_work/'
SHOWN={'2026-12-23':('conductor','trial_summit','trial_plan_pressure','trial_entry'),'2026-12-24':('conductor','conductor_y23','conductor_pf','conductor_p4','conductor_pp','conductor_pl')}
def fee(q,v,buy): return 1.18*(20*-(-int(q)//1755)+v*.0003563)+v*(.00003 if buy else .0015)
keep={}
for day in SHOWN:
    js=json.loads(open(R+f'data/paper/{day}.json','rb').read()); seen={}; keep[day]={}
    for k,b in js.items():
        if not isinstance(b,dict): continue
        for t in b.get('trades') or []:
            e=float(t['entry']); q=int(t['qty'])
            fl=t.get('lock_floor') if t.get('lock_armed') else None; kind='LOCK' if fl else None
            if fl is None and t.get('earned_floor_val'): fl,kind=t['earned_floor_val'],t.get('earned_floor_kind')
            if fl is None and t.get('earned_floor_pct') is not None: fl,kind=e*(1+t['earned_floor_pct']/100),t.get('earned_floor_kind')
            rl=t.get('rules') or {}
            if fl is None and rl.get('floor_px'): fl,kind=rl['floor_px'],rl.get('floor_kind')
            true=bool(t.get('true_fill')); paid=float(t['fill_entry']) if true else float(t.get('entry_ask') or e)
            sold=float(t['fill_exit']) if true else float(t.get('exit_bid') or t['exit'])
            net=float(t['net_rs']) if true else (sold-paid)*q-fee(q,paid*q,True)-fee(q,sold*q,False)
            r=dict(book=k,time_in=t['time_in'],time_out=t.get('time_out'),src=t.get('src'),key=t['key'][-8:],entry=e,paid=paid,best=t.get('best_prem'),floor=fl,kind=kind,sold=sold,net=round(net),pct=round(100*net/(paid*q),2),reason=t['reason'][:60],true=true)
            if k in SHOWN[day]: keep[day].setdefault(k,[]).append(r)
            if fl is not None and fl>=paid and net<0: seen.setdefault((t['key'],t['time_in'],round(e,2),t['reason'][:30]),[]).append(r)
    print('\n==',day,'accounts on the screen')
    for k in SHOWN[day]:
        for r in keep[day].get(k,[]): print('  ',k,r['time_in'],r['time_out'],r['src'],r['key'],'paid',r['paid'],'best',r['best'],'floor',None if r['floor'] is None else round(r['floor'],2),r['kind'],'sold',r['sold'],'net',r['net'],f"{r['pct']} %",r['reason'])
    print('  ALL books of the day: different trades with a floor at or above the price paid that still lost after charges:',len(seen))
    for v in seen.values(): r=v[0]; print('     ',[x['book'] for x in v][:4],len(v),r['time_in'],r['time_out'],r['key'],'paid',r['paid'],'floor',round(r['floor'],2),r['kind'],'sold',r['sold'],r['pct'],'%',r['reason'])
    del js
