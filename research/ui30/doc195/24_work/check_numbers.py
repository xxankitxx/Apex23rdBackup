# Every number in a statement of claims.csv must stand in the document's own line (or in the two lines beside it, for tables). Prints the rest for a look by eye.
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes
_k=ctypes.windll.kernel32; _k.GetCurrentProcess.restype=ctypes.c_void_p; _k.SetPriorityClass.argtypes=[ctypes.c_void_p,ctypes.c_ulong]
_k.SetPriorityClass(_k.GetCurrentProcess(),0x4000)
import csv,re,sys
sys.stdout.reconfigure(encoding="utf-8")
R="D:/ApexOptions/"
DOC=open(R+"docs/195_FULL_PERIOD_TRADES_AND_DYNAMIC_LEVELS_25DEC.md",encoding="utf-8").read().split("\n")
DN=open(R+"docs/195N_CALCULATIONS_25DEC.md",encoding="utf-8").read().split("\n")
W={"one":1,"two":2,"three":3,"four":4,"five":5,"six":6,"seven":7,"eight":8,"nine":9,"ten":10,"eleven":11,"twelve":12,"twenty":20,"twenty-nine":29,"thirty-six":36,"single":1,"zero":0,"half":0.5}
def nums(t):
    t=t.replace("−","-").replace("–","-").replace("₹","")
    t=re.sub(r"(?<=\d),(?=\d{3})","",t); t=re.sub(r"(?<=\d),(?=\d{2},)","",t)
    a=set(re.findall(r"\d+(?:\.\d+)?",t))
    a|={str(v) for w,v in W.items() if re.search(r"\b"+w+r"\b",t.lower())}
    return a
n=bad=0
for r in csv.DictReader(open(R+"research/ui30/doc195/claims.csv",encoding="utf-8-sig",newline="")):
    a=r["line"].split(":"); src=DN if len(a)==2 else DOC; i=int(a[-1])-1
    have=nums(src[i])
    for w in nums(r["statement"]):
        n+=1
        if w in have or w.rstrip("0").rstrip(".") in have or any(h.rstrip("0").rstrip(".")==w for h in have if "." in h): continue
        bad+=1; print(r["no"],r["line"],w,"|",r["statement"][:120])
print("numbers",n,"not in the line",bad)
