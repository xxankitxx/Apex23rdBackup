"""Step 12: the nine research-book trades of 23 and 24 Dec that had a floor at or above the price paid and still lost.
For each: what the floor was worth after both charges if sold exactly there, and how far under the floor the sale landed. Reads only."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json
R='D:/ApexOptions/'
def fee(q,v,buy): return 1.18*(20*-(-int(q)//1755)+v*.0003563)+v*(.00003 if buy else .0015)
def floor_of(t):
    e=float(t['entry'])
    if t.get('lock_armed') and t.get('lock_floor'): return t['lock_floor'],'LOCK'
    if t.get('earned_floor_val'): return t['earned_floor_val'],t.get('earned_floor_kind')
    if t.get('earned_floor_pct') is not None: return e*(1+t['earned_floor_pct']/100),t.get('earned_floor_kind')
    rl=t.get('rules') or {}
    return (rl['floor_px'],rl.get('floor_kind')) if rl.get('floor_px') else (None,None)
nine=[]
for day in ('2026-12-23','2026-12-24'):
    js=json.loads(open(R+f'data/paper/{day}.json','rb').read()); seen=set()
    for k,b in js.items():
        if not isinstance(b,dict): continue
        for t in b.get('trades') or []:
            fl,kind=floor_of(t)
            if fl is None: continue
            e=float(t['entry']); q=int(t['qty']); true=bool(t.get('true_fill'))
            paid=float(t['fill_entry']) if true else float(t.get('entry_ask') or e); sold=float(t['fill_exit']) if true else float(t.get('exit_bid') or t['exit'])
            f=lambda s: 100*((s-paid)*q-fee(q,paid*q,True)-fee(q,s*q,False))/(paid*q)
            sig=(t['key'],t['time_in'],round(e,2),t['reason'][:30])
            if fl>=paid and f(sold)<0 and sig not in seen:
                seen.add(sig); nine.append(1)
                print(day,k,t['time_in'],t['time_out'],kind,'| book price %.2f paid %.2f floor %.2f = %+.2f %% of the book price, %+.2f %% of the price paid | at the floor after charges %+.2f %% | last price at the sale %.2f, sold %.2f = %.2f %% under the floor | result %+.2f %%'%(e,paid,fl,100*(fl/e-1),100*(fl/paid-1),f(fl),float(t['exit']),sold,100*(1-sold/fl),f(sold)))
    del js
print(len(nine),'trades')
