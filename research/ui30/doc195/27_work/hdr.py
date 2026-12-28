import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,glob,gzip,sys,time,math,collections,datetime as dt
R="D:/ApexOptions/"
IST=dt.timezone(dt.timedelta(hours=5,minutes=30))
def hms(t): return dt.datetime.fromtimestamp(t,IST).strftime("%H:%M:%S")
def sec(t):
    d=dt.datetime.fromtimestamp(t,IST); return d.hour*3600+d.minute*60+d.second+d.microsecond/1e6
