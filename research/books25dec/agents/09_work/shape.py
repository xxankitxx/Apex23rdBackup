from lib import *; import collections
X=two(); B=[r for r in X if r['kind']=='book']; C=[r for r in X if r['kind']=='any']
print(len(B),len(C),'check ret=stored',sum(abs(r['ret']-r['stored'])<.05 for r in B))
def pct(a,b): return f'{a}/{b} {100*a/max(b,1):.0f}%'
for nm,Z in(('BOOK',B),('CONTROL',C)):
    print('==',nm,'mean ret %.2f'%np.mean([r['ret'] for r in Z]),'net -.5: %.2f'%(np.mean([r['ret'] for r in Z])-.5))
    for w,x in sorted(collections.Counter(r['w'] for r in Z).items()):
        q=[r for r in Z if r['w']==w]; pk=[100*(max(r['P'][300:301+r['t']-r['i']])/r['e']-1) for r in q]; aft=[100*(max(r['P'][300+r['t']-r['i']:])/r['e']-1)-r['ret'] for r in q]; end=[100*(r['P'][-1]/r['e']-1)-r['ret'] for r in q]
        print(w,x,'mean %.1f best %.1f | after sale: went 10 higher %s, mean 15:00 less sale %+.1f median %+.1f'%(np.mean([r['ret'] for r in q]),np.mean(pk),pct(sum(a>=10 for a in aft),x),np.mean(end),np.median(end)))
    for L in(5,10,18):
        n=lost=dip0=up5=up10=dn5=0; n2=0; res=[];fut=[];h5=h10=0
        for r in Z:
            seg=100*(r['P'][300:]/r['e']-1); T=r['t']-r['i']; s=first(seg[:T+1]>=L)
            if s is None: continue
            n+=1; lost+=r['ret']<=.5; res.append(r['ret'])
            f=seg[s:]; # free of the book's own exits, to 15:00
            a=first(f>=L+5); b=first(f<=L-5); h5+= (a is not None and (b is None or a<b))
            a=first(f>=L+10); b=first(f<=L-10); h10+=(a is not None and (b is None or a<b)); fut.append(f[-1])
        print('+%d'%L,'reached in trade',pct(n,len(Z)),'lost',pct(lost,n),'avg end %+.1f'%np.mean(res),'| free: 5 more before 5 less',pct(h5,n),'10 more before 10 less',pct(h10,n),'15:00 avg %+.1f med %+.1f'%(np.mean(fut),np.median(fut)))
    print('by first level distance');
    for lo,hi in((15,25),(25,40),(40,60),(60,115)):
        q=[(r,next((abs(v-r['S'][r['i']]) for v in r['lv'] if (v-r['S'][r['i']])*r['d']>=15),0)) for r in Z]; q=[r for r,v in q if lo<=v<hi]
        if q: h=[r['ret'] for r in q if r['w']=='BOOK']; print(lo,hi,len(q),'level hit',pct(len(h),len(q)),'mean at hit %.1f'%np.mean(h),'all %.2f'%np.mean([r['ret'] for r in q]),'lost',pct(sum(r['ret']<=.5 for r in q),len(q)))
    if nm=='BOOK':
        hb=[100*(max(r['P'][300:301+r['t']-r['i']])/r['e']-1)-r['ret'] for r in Z]; print('handback mean %.1f'%np.mean(hb))
