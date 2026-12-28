"""Agent 03. The same count on the 471 sessions BEFORE the books were picked (14 Nov 2024 to 16 Oct 2026), rebuilt trades of
research/live23dec/M/out2/hist.jsonl (rules as they stand, middle version), option price at 60 / 120 s read from the option's own minute bar
(straight line from the bar's open to its close, kept inside its high and low). Cost 0.51 % of the price paid, as in that study.
DESIGN fixed before any cell was looked at. An outside check on the paper record, not a record of live trades."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,sqlite3,sys,time,csv
t0=time.time(); H='D:/ApexOptions/research/ui30/doc195/03_work/'
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True)
rows=[json.loads(l) for l in open('D:/ApexOptions/research/live23dec/M/out2/hist.jsonl',encoding='utf-8')]
rows=sorted((x for x in rows if 'skip' not in x and x['day']<='2026-10-16'),key=lambda x:x['day'])
out=[];miss=0
for x in rows:
    seen=[]
    for b in('apex_edge','spot_orb45'):
        for t in x[b+':path']:
            i=t['i']+1
            if any(k==(t['K'],t['rr']) and abs(i-j)<=5 for k,j in seen): continue
            seen.append(((t['K'],t['rr']),i)); r=dict(day=x['day'],book=b,i=i,o=t['o'],e=t['e'],net=round(100*(t['x']/t['e']-1)-.51,3),zero=int(x['exp']==x['day']))
            m0=(i+30)//60; m1=(i+120)//60; ts=lambda m:f"{x['day']} {(555+m)//60:02d}:{(555+m)%60:02d}"
            q={}
            for row in con.execute("select ts,o,h,l,c from bars where kind='opt' and expiry=? and strike=? and right=? and interval='1minute' and ts between ? and ?",(x['exp'],t['K'],'call' if t['rr']=='CE' else 'put',ts(m0),ts(m1)+':59')):
                q[int(row[0][11:13])*60+int(row[0][14:16])-555]=row[1:]
            for h in(30,60,120):
                s=i+h; v=''
                if t['o']-i>=h:
                    z=q.get(s//60)
                    if z is None: miss+=1
                    else: p=z[0]+(z[3]-z[0])*(s%60)/59; p=min(max(p,z[2]),z[1]); v=round(100*(p/t['e']-1)-.51,3)
                r[f'v{h}']=v; r[f'open{h}']=int(t['o']-i>=h)
            out.append(r)
    if time.time()-t0>50: print('stopped at',x['day']); break
with open(H+'hist_marks.csv','w',newline='') as f: w=csv.DictWriter(f,fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
print(len(out),'trades',len({r['day'] for r in out}),'days, bars missing',miss,f'{time.time()-t0:.0f}s')
