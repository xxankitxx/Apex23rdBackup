from rules import *
S={'today':{}}
for a in(12,15,18,22,26):
    for t in(6,8,10,12,15): S[f'lock {a}/{t}']=dict(arm=a,tr=t)
S['no lock']=dict(arm=9999)
for s in(6,8,10,12,15,20,25,99): S[f'stop {s}']=dict(stop=s)
A=run(S); L=[r for r in A if r['set']=='live'];B=[r for r in A if r['set']=='book'];C=[r for r in A if r['set']=='any']
for k in S:
    f=lambda Z:(sum(r['o'][k][0]<=0 for r in Z),np.mean([r['o'][k][0] for r in Z])); l,lm=f(L);b,bm=f(B);c,cm=f(C); x=np.mean([r['o'][k][0] for r in L if r['day']!='2026-12-08'])
    print(f'{k:12} live lost {l}/47 {lm:+.2f} (no 8 Dec {x:+.2f}) | two years lost {b}/537 {bm:+.2f} | control lost {c} {cm:+.2f}')
print('--- give-backs, today ladder')
for n,Z in(('live',L),):
    for q in(5,10,18):
        p=[r for r in Z if r['pk'][0]>=q]; g=[r for r in p if r['o']['today'][0]<=0]; print(n,'+%d'%q,len(p),'lost',len(g),[ (r['day'][5:],r['tm'],r['c'],round(r['pk'][0],1),round(r['o']['today'][0],1)) for r in g])
    for w in('BOOK','LOCK','STOP','RANGE','TIME'):
        p=[r for r in Z if r['o']['today'][2]==w]
        if p: print(w,len(p),'mean %+.1f best %+.1f handback %.1f'%(np.mean([r['o']['today'][0] for r in p]),np.mean([r['pk'][0] for r in p]),np.mean([r['pk'][0]-r['o']['today'][0] for r in p])))
    print('mean best %.1f handback %.1f'%(np.mean([r['pk'][0] for r in Z]),np.mean([r['pk'][0]-r['o']['today'][0] for r in Z])))
Q=[r for r in two() if r['kind']=='book']; e=np.array([r['e'] for r in Q]); ret=np.array([r['ret']-.51 for r in Q]); T=np.array([(r['t']-r['i'])/60 for r in Q]); st=np.array([r['w']=='STOP' for r in Q])
pts=np.array([abs(r['S'][r['t']]-r['S'][r['i']]) for r in Q]); ex=np.array([r['exp'] for r in Q])
print('two years by price of the option')
for a,b in((0,80),(80,120),(120,160),(160,220),(220,900)):
    m=(e>=a)&(e<b); print(a,b,m.sum(),'expiry share %.0f%%'%(100*ex[m].mean()),'stopped %.0f%%'%(100*st[m].mean()),'stopped within 5 min %.0f%%'%(100*(st&(T<=5))[m].mean()),'Nifty points at the stop %.0f'%np.median(pts[m&st]),'mean %+.2f'%ret[m].mean(),'lost %.0f%%'%(100*(ret[m]<=0).mean()))
J=pickle.load(open('res.pkl','rb')); z=[r for r in J if r['set']=='live']; c=sorted([(round(r['o']['N1 5.00'][0]-r['o']['base'][0],1),r['day'][5:],r['tm']) for r in z]); print('N1 5 live changes',c[:6],c[-6:]); z=[r for r in J if r['set']=='book']; c=sorted([r['o']['N1 5.00'][0]-r['o']['base'][0] for r in z]); print('two years: without its 5 best',round(sum(c[:-5]),0),'of',round(sum(c)),'top',np.round(c[-5:],0))
