# Which patches are already in the live files? Reads only. Share of each patch's added lines found in the live file.
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes
_k=ctypes.windll.kernel32; _k.GetCurrentProcess.restype=ctypes.c_void_p; _k.SetPriorityClass.argtypes=[ctypes.c_void_p,ctypes.c_ulong]
_k.SetPriorityClass(_k.GetCurrentProcess(),0x4000)
import time
T0=time.time()
R="D:/ApexOptions/"; W=R+"research/ui30/doc195/"
P="""01_work/doc195_section1 01_work/missing_export 02_work/archive_fix/archive_fix 02_work/fill_floor/fill_floor
03_work/pair_count_from_30s 03_work/too_few_to_count 04_work/giveback_app 04_work/giveback_card 04_work/giveback_engine 04_work/locktag_app
05_work/even_price 05_work/even_price_after04 06_work/195M_names_and_search 06_work/195_giveback_row 06_work/195_section4_table
07_work/1_levels 07_work/2_restart 08_work/08_card 08_work/08_word 09_work/A_mid_step_quote 09_work/B_restart_record
10_work/1_tests_right 10_work/2_reading_stays 10_work/3_reload_keeps_tests 11_work/11_record 11_work/11_zones_added 11_work/11_zones_switch
12_work/fix/a_held_pair 12_work/fix/b_held_place 13_work/blind_ahead 13_work/doc195_13 16_work/16_record 18_work/18_on_level
22_work/22_level_picture 25_work/195_doc_corrected 25_work/missing_export_v2 25_work/t5/195M_wording 26_work/even_price_fix
26_work/giveback_card_now 27_work/A_test176_display""".split()
cache={}
def live(f):
    f=f.replace("\\","/")
    for cut in ("b/","a/"):
        if f.startswith(cut): f=f[2:]
    i=f.find("apex/"); j=f.find("docs/"); k=f.find("tests/"); m=f.find("research/")
    cand=[x for x in (i,j,k,m) if x>=0]
    if cand: f=f[min(cand):]
    p=R+f
    if p in cache: return p,cache[p]
    if not os.path.exists(p):
        b=os.path.basename(f)
        for d in ("apex/static/","apex/","apex/engine/","docs/","tests/"):
            if os.path.exists(R+d+b): p=R+d+b; break
    if p not in cache:
        try: cache[p]=set(l.strip() for l in open(p,encoding="utf-8",errors="replace"))
        except OSError: cache[p]=None
    return p,cache[p]
for n in P:
    try: lines=open(W+n+".patch",encoding="utf-8",errors="replace").read().split("\n")
    except OSError: print(n,"NO FILE"); continue
    cur=None; res={}
    for l in lines:
        if l.startswith("+++ "): cur=l[4:].split("\t")[0].strip(); res[cur]=[0,0,0,0]; continue
        if l.startswith("--- ") or cur is None: continue
        if l[:1] in "+-" and l[:1]:
            s=l[1:].strip()
            if len(s)<8: continue
            t=live(cur)[1]; a=0 if l[0]=="+" else 2
            res[cur][a+1]+=1
            if t and s in t: res[cur][a]+=1
    print(n,"|"," ; ".join(f"{os.path.basename(live(k)[0])}{'' if live(k)[1] is not None else '(new)'} new {v[0]}/{v[1]} old {v[2]}/{v[3]}" for k,v in res.items()),flush=True)
print("seconds",round(time.time()-T0,1))
