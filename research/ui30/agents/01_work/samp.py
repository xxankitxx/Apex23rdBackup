import sys,runpy,threading,time,collections,os
main=threading.main_thread().ident;C=collections.Counter()
def f():
    t0=time.time()
    while time.time()-t0<85:
        time.sleep(.02)
        fr=sys._current_frames().get(main);st=[]
        while fr: st.append(f"{os.path.basename(fr.f_code.co_filename)}:{fr.f_code.co_name}:{fr.f_lineno if 'build_tape' in fr.f_code.co_filename else ''}");fr=fr.f_back
        if any(':tick:' in s or ':side:' in s or 'main:' in s for s in st):
            C['ALL']+=1
            for s in set(st): C[s]+=1
    for k,v in C.most_common(45): print(v,k)
    os._exit(0)
threading.Thread(target=f,daemon=True).start()
sys.argv=['build_tape.py','t','2026-12-24','09:16','09:20']
runpy.run_path('D:/ApexOptions/research/ui30/rig/build_tape.py',run_name='__main__')
