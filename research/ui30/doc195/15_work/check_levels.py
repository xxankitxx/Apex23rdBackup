"""Own reading of the ORIGINAL ledgers for three days, against the extraction agent 14 made of all days. No outcomes."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,csv,sys,time
P='D:/ApexOptions/data/paper/'; L='D:/ApexOptions/research/ui30/doc195/14_work/levels/'
for day in sys.argv[1:]:
    t0=time.time()
    js=json.load(open(P+day+'.json',encoding='utf-8'))
    mine={}
    for book,b in js.items():
        if not isinstance(b,dict): continue
        for i,t in enumerate(b.get('trades') or []):
            sr=t.get('sr_in') or {}
            mine[(book,i)]=(t.get('key'),round(t.get('t_in') or 0,3),sr.get('px'),[tuple(x) for x in (sr.get('sup') or [])],[tuple(x) for x in (sr.get('res') or [])])
    n=bad=0
    def lv(s): return [(float(p.split('|')[0]),p.split('|')[1]) for p in s.split(';')] if s else []
    for r in csv.DictReader(open(L+day+'.csv',encoding='utf-8')):
        m=mine.pop((r['book'],int(r['row']))); n+=1
        o=(r['key'],round(float(r['t_in'] or 0),3),float(r['px']) if r['px'] else None,lv(r['sup']),lv(r['res']))
        if m[0]!=o[0] or m[1]!=o[1] or (m[2] is None)!=(o[2] is None) or (m[2] is not None and abs(m[2]-o[2])>1e-9) or m[3]!=o[3] or m[4]!=o[4]:
            bad+=1
            if bad<3: print(m,o)
    print(day,'rows',n,'different',bad,'left over',len(mine),f'{time.time()-t0:.1f}s')
