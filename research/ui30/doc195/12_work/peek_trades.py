import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import csv
R='D:/ApexOptions/'
for f in ('docs/195B_QUOTE_PATH_AUDIT_25DEC.csv','docs/195G_ACCOUNT_FILLS_25DEC.csv','docs/195D_LIVE_STRUCTURE_COVERAGE_25DEC.csv','docs/195A_RECORDED_LEVELS_25DEC.csv'):
    with open(R+f,encoding='utf-8-sig',newline='') as fh:
        r=csv.reader(fh); h=next(r); a=next(r); b=next(r)
    print('==',f,len(h))
    for x,y,z in zip(h,a,b): print('  ',x,'|',y[:60],'|',z[:60])
