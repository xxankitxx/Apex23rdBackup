import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import glob,re,csv
rx=re.compile(r'"t":([\d.]+),"spot":([\d.]+|null),"fut":([\d.]+|null),"atm":([\d.]+|null)')
w=csv.writer(open('atm_minutes.csv','w',newline='')); w.writerow(['day','t','spot','fut','atm'])
n=0
for f in sorted(glob.glob('D:/ApexOptions/data/paper/ideas_*.jsonl')):
    day=f[-16:-6]; k=0
    with open(f,encoding='utf-8') as fh:
        for l in fh:
            if '"kind":"snap"' not in l[:40]: continue
            m=rx.search(l[:300])
            if m: w.writerow([day,*m.groups()]); k+=1
    n+=k; print(day,k,end='; ')
print('\n',n)
