from lib import *; import pickle,os,re as rx
T0=time.time(); LIM=212
def left(): return LIM-(time.time()-T0)
J=[(g,f,'LR') for f in('NARROW','WIDE','LEAVEOUT') for g in('SIZE','WIN','STRAIGHT','SAME')]+[('SIZE','BOOK','LR')]+[('SIZE','WIDE','GB'),('WIN','WIDE','GB'),('SAME','WIDE','GB'),('SIZE','NARROW','GB'),('WIN','NARROW','GB'),('STRAIGHT','WIDE','GB'),('SIZE','LEAVEOUT','GB'),('SIZE','BOOK','GB'),('SAME','NARROW','GB'),('STRAIGHT','NARROW','GB')]
def fam(b): 
    m=rx.match(r'(t28|lvl|spot_dual|c20|fx|fr|rx|tp|pgb|pm|lw|ts|st15|m\d|gap|n0\d|s0\d|p0\d|fade|spot_dc12|spot_ft|edge|apex|spot_orb|spot_pb|thr|futures|adv)',b); m=m.group(1) if m else 'other'
    return 'leader' if m in('c20','fx','fr','rx','tp','pgb','pm','lw','ts','st15') else 'fut' if m[0]=='m' or m in('gap','futures') else m
def bookcols():
    F=M.book.map(fam); D=pd.get_dummies(F).astype('float32'); a=np.full(len(M),np.nan,'float32')
    for f in F.unique():
        k=(F==f).values
        for d in range(1,len(DAYS)):
            p=k&(di<d); q=k&(di==d)
            if p.sum()>=20 and q.any(): a[q]=np.average(cost[p],weights=W[p])*p.sum()/(p.sum()+200)
    return np.column_stack([D.values,a])
undone=0
for g,f,m in J:
    fn=f's_{g}_{f}_{m}.pkl'; ck=fn+'.part'
    if os.path.exists(fn): continue
    if left()<30: undone+=1; continue
    cols=NARROW if f=='NARROW' else WIDE; A=X[cols].values; A=np.column_stack([A,bookcols()]) if f=='BOOK' else A
    y=target(g); st,fi=(S_NAR,0) if f=='NARROW' else (S_WIDE,W0)
    if f=='LEAVEOUT': st=W0
    s,q,done=pickle.load(open(ck,'rb')) if os.path.exists(ck) else (np.full(len(M),np.nan),np.full((len(DAYS),3),np.nan),0); ok=np.isfinite(y)&~re&(di>=fi); step=3 if f!='LEAVEOUT' else 6; B=[list(range(b,min(b+step,len(DAYS)))) for b in range(st,len(DAYS),step)]; mx=0
    for n,b in enumerate(B):
        if n<done: continue
        if left()<max(mx*1.3,15): break
        a=time.time(); tr=ok&(di<b[0]) if f!='LEAVEOUT' else ok&~np.isin(di,b); te=np.isin(di,b); u,v=fit(A,y,tr,te,m); s[te]=v; q[b]=np.percentile(u,[50,80,90]); done=n+1; pickle.dump((s,q,done),open(ck,'wb')); mx=max(mx,time.time()-a); print(fn,n,round(time.time()-a,1),round(time.process_time()),flush=True)
    if done==len(B): os.replace(ck,fn); pickle.dump((s,q),open(fn,'wb')); print('done',fn,round(time.time()-T0),flush=True)
    else: undone+=1
print('UNDONE',undone) if undone else print('ALLDONE')
