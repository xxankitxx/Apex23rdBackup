# How long each level stays the nearest tested one, how often the pair changes and what that wipes. Time-weighted over the session.
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,sys,statistics as st
TMP='C:/Users/Ankit Madhogaria/AppData/Local/Temp/claude/s/656832260553/scratchpad/doc195_11/'
def read(name):
    R=json.load(open(TMP+name+'.json')); out=[]
    for i,r in enumerate(R):
        step=min(4.5,R[i+1][0]-r[0]) if i+1<len(R) else .5
        out.append((r,step))
    return out
def go(name):
    R=read(name); tot=sum(s for _,s in R); usable=sum(s for r,s in R if r[1]==1); one=both=0; changes=dict(replaced_one=0,replaced_both=0,lost=0,wiped=0,gap=0,came=0); lives=[]; wiped_data=0
    cur=None; born=None; prev=None; b30=b5=0; hist={}       # history of the pair as the page keeps it
    s30={'sup':0,'res':0}; s5={'sup':0,'res':0}; ident={'sup':[None,None],'res':[None,None]}; sidelife={'sup':[],'res':[]}; repl={'sup':0,'res':0}
    for r,step in R:
        if r[1]!=1: continue
        t,_,gen,gaps,sup,res=r[:6]
        if sup or res: one+=step
        if sup and res: both+=step
        pair=(gen,gaps,sup[0],res[0]) if sup and res else None
        if pair!=cur:
            if cur is not None:
                lives.append(t-born)
                if pair is None: changes['wiped' if cur[0]!=gen else 'gap' if cur[1]!=gaps else 'lost']+=1
                elif cur[0]!=gen: changes['wiped']+=1
                elif cur[1]!=gaps: changes['gap']+=1
                else: changes['replaced_both' if (cur[2]!=pair[2] and cur[3]!=pair[3]) else 'replaced_one']+=1
            elif pair is not None: changes['came']+=1
            cur=pair; born=t
        if pair is not None:
            if t-born>=30: b30+=step
            if t-born>=300: b5+=step
        # each side by itself: the same level (same zone of the same chart) has stood nearest without a break for 30 s / 5 min
        for k,x in (('sup',sup),('res',res)):
            i=(gen,x[0]) if x else None
            if i!=ident[k][0]:
                if ident[k][0] is not None: sidelife[k].append(t-ident[k][1]); repl[k]+=1
                ident[k]=[i,t]
            if i is not None:
                if t-ident[k][1]>=30: s30[k]+=step
                if t-ident[k][1]>=300: s5[k]+=step
    p=lambda x:f'{100*x/tot:5.1f}%'
    q=lambda a,f:round(sorted(a)[int(f*(len(a)-1))],1) if a else None
    print(f'{name:12s} session {tot/3600:.2f} h  futures usable {p(usable)}  one side tested {p(one)}  both {p(both)}')
    print(f'    pair: appeared {changes["came"]}, ended {len(lives)}: one level replaced {changes["replaced_one"]}, both {changes["replaced_both"]}, one side gone {changes["lost"]}, chart thrown away {changes["wiped"]}, restarted after a gap {changes["gap"]}; life s 25/50/75/90 % {[q(lives,f) for f in (.25,.5,.75,.9)]}')
    print(f'    pair difference over 30 s there {p(b30)}, over 5 min {p(b5)}')
    print(f'    support: same level nearest for 30 s {p(s30["sup"])}, 5 min {p(s5["sup"])}, changed {repl["sup"]} times, life {[q(sidelife["sup"],f) for f in (.25,.5,.75)]}; resistance {p(s30["res"])}, {p(s5["res"])}, {repl["res"]}, {[q(sidelife["res"],f) for f in (.25,.5,.75)]}')
for n in sys.argv[1:]: go(n)
