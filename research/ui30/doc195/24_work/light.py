# Light checks of the limits listed in 195N (lines 3, 8, 9, 11, 12, 13, 14, 15). Reads docs/195* only.
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes,csv,re,time,sys,collections
_k=ctypes.windll.kernel32; _k.GetCurrentProcess.restype=ctypes.c_void_p; _k.SetPriorityClass.argtypes=[ctypes.c_void_p,ctypes.c_ulong]
_k.SetPriorityClass(_k.GetCurrentProcess(),0x4000)
import numpy as np
t0=time.time()
print('python',sys.version.split()[0],'numpy',np.__version__)
def rd(p): return csv.DictReader(open(p,encoding='utf-8-sig',newline=''))
txt=open('docs/195N_CALCULATIONS_25DEC.md',encoding='utf-8').read()
code='\n'.join(re.findall(r'```python\n(.*?)```',txt,re.S))
print('195N code lines',code.count('\n'),'imports:',sorted(set(re.findall(r'^\s*(?:from|import) [^\n]+',code,re.M))))
print("open modes:",collections.Counter(re.findall(r"open\((?:[^()]|\([^()]*\))*?'([rwxab]+b?t?)'",code)), 'np.savez',code.count('savez'),'apex imported','apex' in ' '.join(re.findall(r'^\s*(?:from|import) [^\n]+',code,re.M)))
# 195A
n=0;filled=collections.Counter();bk=0;hd=None;sel=0;dates=set()
for r in rd('docs/195A_RECORDED_LEVELS_25DEC.csv'):
    n+=1
    if hd is None: hd=list(r)
    for k in ('first_break_s','first_break_kind','first_break_px','first_break_level','trigger_bid','trigger_ask','break_count','levels_px','support','resistance'):
        if r.get(k) not in ('',None): filled[k]+=1
    if r.get('break_count') not in ('','0',None): bk+=1
    if r['selected'] in ('1','True','true'): sel+=1
    dates.add(r['session'])
print('195A rows',n,'dates',len(dates),'selected',sel,'break_count above 0',bk,dict(filled))
# 195K
rows=list(rd('docs/195K_AT_CONTACT_25DEC.csv')); k=list(rows[0]); print('195K',len(rows),k)
rows2=[r for r in rows]
dk=[c for c in k if c in('session','date','day')][0]
early=[r for r in rows if r[dk]<'2026-12-01']; late=[r for r in rows if r[dk]>='2026-12-01']
print('195K early',len(early),'late',len(late),'dates',len({r[dk] for r in early}),len({r[dk] for r in late}))
for c in k:
    e=sum(r[c]=='' for r in early); l=sum(r[c]=='' for r in late)
    if e or l: print('   empty in',c,'early',e,'late',l)
rowsJ=0;dj=set();kj=None;tasks=collections.Counter()
for r in rd('docs/195J_DECEMBER_VALIDATION_25DEC.csv'):
    rowsJ+=1
    if kj is None: kj=list(r)
    dj.add(r[[c for c in kj if c in('session','date','day')][0]])
print('195J',rowsJ,'first/last date',min(dj),max(dj),len(dj),kj)
# G and L paired
G=list(rd('docs/195G_ACCOUNT_FILLS_25DEC.csv'));L=list(rd('docs/195L_SIZE_CHECKPOINTS_25DEC.csv'))
print('195G',len(G),list(G[0])[:60]);print('195L',len(L),list(L[0]))
print('seconds',round(time.time()-t0,1))
