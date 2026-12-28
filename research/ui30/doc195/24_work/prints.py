# Checks the fingerprints of docs/195O, and compares them with docs/194D for the files both name.
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes,csv,hashlib,json,time
_k=ctypes.windll.kernel32; _k.GetCurrentProcess.restype=ctypes.c_void_p; _k.SetPriorityClass.argtypes=[ctypes.c_void_p,ctypes.c_ulong]
print('low priority set:',_k.SetPriorityClass(_k.GetCurrentProcess(),0x4000))
W='research/ui30/doc195/24_work/'; J=W+'prints.json'
done=json.load(open(J)) if os.path.exists(J) else {}
def rows(p):
    r=list(csv.DictReader(open(p,encoding='utf-8-sig'))); k=list(r[0]); return [(x[k[0]].replace('\\','/'),int(x[k[1]]),x[k[2]]) for x in r]
O=rows('docs/195O_FILE_FINGERPRINTS_25DEC.csv'); D={a:(b,c) for a,b,c in rows('docs/194D_FILE_FINGERPRINTS_25DEC.csv')}
t=time.time()
for f,b,h in O:
    if f in done: continue
    if time.time()-t>45: break
    s=hashlib.sha256(); n=0
    with open(f,'rb') as fh:
        while True:
            c=fh.read(1<<20)
            if not c: break
            s.update(c); n+=len(c)
    done[f]=[n,s.hexdigest()]
json.dump(done,open(J,'w'))
same=[f for f,b,h in O if f in done and done[f]==[b,h]]
diff=[(f,b,done[f][0]) for f,b,h in O if f in done and done[f]!=[b,h]]
print('listed',len(O),'read',len(done),'same',len(same),'different',len(diff),'seconds',round(time.time()-t,1))
for d in diff: print('  differs',d)
both=[(f,D[f][1]==h) for f,b,h in O if f in D]
print('files named in 194D too:',len(both),'same print there:',sum(x[1] for x in both),[x[0] for x in both if not x[1]])
