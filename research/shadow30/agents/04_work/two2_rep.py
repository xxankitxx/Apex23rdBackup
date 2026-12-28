import json,numpy as np; W='D:/ApexOptions/research/shadow30/agents/04_work/'; F=.51
R=[json.loads(l) for l in open(W+'two2.jsonl')]; print('days',len(R),'skipped',[r for r in R if 'skip' in r][:3]); R=[r for r in R if 'skip' not in r and r['tr']]; T=[(r['day'],x) for r in R for x in r['tr']]
print('same as first pass: %.1f %%'%(100*np.mean([abs(x['old'][0]-x['RG']['none'])<.05 and abs(x['old'][3]-x['LT']['A2'])<.05 for _,x in T])))
cp=lambda v:(np.prod([1+(x-F)/100 for x in v])-1)*100
for b in('RG','LT'):
    n=np.array([x[b]['none'] for _,x in T]); a=np.array([x[b]['A2'] for _,x in T]); m=np.array([x[b]['m2'] for _,x in T]); m1=np.array([x[b]['m1'] for _,x in T])
    s=(a-n).sum(); g=(m-n[:,None]).sum(0); print(b,'trades',len(T),'A2 sum of change %+.0f; moved copies: middle %+.0f, 5-95 %%: %+.0f to %+.0f; real beats %.0f %%; changed real %d moved %.0f | moved A1 middle %+.0f'%(s,np.median(g),*np.percentile(g,[5,95]),100*(g<s).mean(),(abs(a-n)>.01).sum(),(abs(m-n[:,None])>.01).sum(0).mean(),np.median((m1-n[:,None]).sum(0))))
    D=[[ (x[b]['none'],x[b]['A2'],x[b]['m2']) for x in r['tr']] for r in R]; z=np.array([[cp([t[1] for t in d])-cp([t[0] for t in d])]+[cp([t[2][q] for t in d])-cp([t[0] for t in d]) for q in range(40)] for d in D]); mz=z.mean(0); print('   day gain real %+.2f; moved middle %+.2f, 5-95 %%: %+.2f to %+.2f; beats %.0f %%'%(mz[0],np.median(mz[1:]),*np.percentile(mz[1:],[5,95]),100*(mz[1:]<mz[0]).mean()))
    w=np.sort(z[:,0]); print('   day gain without best 5 days %+.2f, days better/worse %d/%d'%(w[:-5].sum()/(len(w)-5),(w>.01).sum(),(w<-.01).sum()))
