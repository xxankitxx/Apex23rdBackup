"""Step 17: is a giveback an alarm? Fixed before looking: the setting of the page's own remark (apex/engine/cmt_pair.py): best at least +5 % over the
price paid, then half of that best gone (first such second), and the first second when all of it is gone. Best bid, fresh packets only, 282 usable trades.
Reported: how many ended as winners, and final result against the mark (whole quantity at the best bid, both charges) at that second. One setting, no search."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,math,time,random,numpy as np
R='D:/ApexOptions/'; H=R+'research/ui30/doc195/04_work/'; t0=time.time(); F=H+'halfback.json'
P=[r for r in json.load(open(H+'paths.json')) if r['ok'] and r['hi']>=5]; J=json.load(open(H+'acct.json')); out=json.load(open(F)) if os.path.exists(F) else {}
def fee(q,v,buy,day): return 1.18*(20*-(-int(q)//(3510 if day<'2026-11-02' else 1755))+v*.0003563)+v*(.00003 if buy else .0015)
for day in sorted({r['day'] for r in P}):
    if day in out: continue
    if time.time()-t0>45: print('stopped before',day,'run again'); break
    z=np.load(R+f'research/books25dec/px/{day}.npz',allow_pickle=False); ix={str(x):i for i,x in enumerate(z['keys'])}; base=int(z['base']); A=z['a']; AG=z['age']; L=[]
    for r in (r for r in P if r['day']==day):
        ti=float(J[day]['trades'][r['n']-1]['t_in']); q=r['qty']; paid=r['paid']; a=np.round(A[ix[r['key']]].astype(float),2); ag=AG[ix[r['key']]]
        i=math.floor(ti)-base; j=math.floor(ti+r['hold'])-base; s=np.arange(i+1,j); bid,ask=a[s,1],a[s,3]
        with np.errstate(invalid='ignore'): ok=(ag[s]==0)&(bid>0)&(ask>=bid)&(ask<=1.05*bid)&(a[s,2]>0)&(a[s,4]>0)
        b=bid[ok]; g=100*(b/paid-1); top=np.maximum.accumulate(g); d=dict(n=r['n'],out=r['out'],hi=r['hi'],src=r['src'])
        for name,share in (('half',.5),('all',0.)):
            k=np.where((top>=5)&(g<=share*top))[0]
            if len(k): x=b[k[0]]; d[name]=round(float((x-paid)*q-fee(q,paid*q,True,day)-fee(q,x*q,False,day)),2)
        L.append(d)
    out[day]=L; del A,AG,z
json.dump(out,open(F,'w')); X=[dict(x,day=d) for d,v in out.items() for x in v]
print(len(X),'of',len(P),'trades that reached +5 % at the bid',round(time.time()-t0,1),'s')
if len(X)==len(P):
    for name in ('half','all'):
        Y=[x for x in X if name in x]; w=sum(x['out']>0 for x in Y); diff=[x['out']-x[name] for x in Y]; D={}
        for x,v in zip(Y,diff): D.setdefault(x['day'],[]).append(v)
        random.seed(195); ds=list(D.values()); sim=sorted(sum(sum(random.choice(ds)) for _ in ds) for _ in range(4000))
        print(f'{name} of the best gone at some point: {len(Y)} trades, {w} still won ({100*w/len(Y):.0f} %), {len(Y)-w} lost; result against selling at that second: {sum(diff):+,.0f} in all, better in {sum(v>0 for v in diff)}; whole days resampled, 95 of 100: {sim[100]:+,.0f} to {sim[3899]:+,.0f}')
        Z=[x for x in Y if x['src'] in('apex_edge','spot_orb45')]; print('     the two live books only:',len(Z),'trades,',sum(x['out']>0 for x in Z),'still won, against selling then',f"{sum(x['out']-x[name] for x in Z):+,.0f}")
    N=[x for x in X if 'half' not in x]; print('never fell back by half:',len(N),'trades,',sum(x['out']>0 for x in N),'won')
