"""Step 14: (a) the live account's one lock since 23 Dec, floor when it armed and at the end; (b) the daily file's drawdown column."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,csv,re
R='D:/ApexOptions/'; H=R+'research/ui30/doc195/04_work/'
js=json.loads(open(R+'data/paper/2026-12-24.json','rb').read())
for b in ('conductor','spot_orb45'):
    for t in js[b]['trades']:
        if t.get('lock_armed'):
            print(b,{k:v for k,v in t.items() if 'lock' in k or k in('time_in','time_out','entry','exit','best_prem','fill_entry','fill_exit','net_rs','reason')})
            paid=t.get('fill_entry') or t['entry']; m=t.get('lock_armed_px')
            if m: print('   floor when it armed',round(m*.9,2),'%+.2f %% of the price paid'%(100*(m*.9/paid-1)))
            print('   last floor %+.2f %% of the price paid'%(100*(t['lock_floor']/paid-1)))
rows=list(csv.DictReader(open(R+'docs/195I_DAY_RESULTS_25DEC.csv',encoding='utf-8-sig'))); print(list(rows[0].keys()))
P=json.load(open(H+'paths.json')); D={}
for r in P: D.setdefault(r['day'],[]).append(r['out'])
cols=[k for k in rows[0] if re.search('draw|dd|give|down|fall',k,re.I)]; print('columns that measure a fall:',cols)
for col in cols:
    same=[]; bad=[]
    for r in rows:
        c=pk=0.; dd=0.
        for x in D[r['date']]: c+=x; pk=max(pk,c); dd=max(dd,pk-c)
        v=abs(float(r[col] or 0)); (same if abs(v-dd)<.03 else bad).append((r['date'],v,round(dd,2),round(pk-c,2)))
    print(col,'| equals the largest fall from the day\'s running high counted from zero on',len(same),'of',len(rows),'| differs',bad[:5])
never=[d for d in D if max([sum(D[d][:i+1]) for i in range(len(D[d]))])<=0]
print('days never above zero',len(never),'; on them the column is not zero on',[ (r['date'],r[cols[0]]) for r in rows if r['date'] in never][:20] if cols else None)
