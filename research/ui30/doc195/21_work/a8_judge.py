"""December, once, with the frozen numbers. 'fit' prints the same table for the fit days."""
from core import *
from a4_band import simple,FX
import sys
D=table(sys.argv[1]=='dec');r=D['real'];ex=D['exp'];h=D['h'];print('DAYS','December' if sys.argv[1]=='dec' else 'Oct+Nov','| looks',len(r),'| days',len(np.unique(D['day'])),'| expiry days',len(np.unique(D['day'][ex])))
for y,f,b in (('S',1.12,4.65),('Fs',1.,2.03)):
    x=D[y+'1']-D[y];G=groups(D,x);v=G['20']|G['40'];u=v|G['still'];W=ways(D,x);W['K0']=k0(D,x);W['NEW']=simple(D,x,f)
    if y=='S':W['delta x 1.121']=D['delta']*1.121*x;W['delta 1.14/1.10']=D['delta']*x*np.where(x>0,1.1445,1.0952)
    print('\nmove on',{'S':'the index','Fs':'the forward'}[y])
    for n,m in (('moves of 20 and 40',v),('  other days',v&~ex),('  expiry days',v&ex),('  still',G['still'])):print(f"  {n:20s} n {m.sum():5d} mean size: "+' '.join(f"{k.split()[0]+(' '+k.split()[-1] if k[:5]=='delta' else '')} {np.abs(r-W[k])[m].mean():.2f}" for k in W))
    for k in ('a delta','b +gamma','c1 +decay calendar','c2 +decay engine','d page'):
        q=(np.abs(r-W[k])-np.abs(r-W['NEW']))[v];lo,hi=boot(D['day'][v],q);n=len(np.unique(D['day'][v]));dd=np.array([q[D['day'][v]==d].mean() for d in np.unique(D['day'][v])]);print(f"     {k:20s} larger than NEW by {q.mean():+.3f} ({lo:+.3f} to {hi:+.3f}) rupees a unit; days on which NEW was better {int((dd>0).sum())} of {n}")
    e=r-W['NEW'];hb=b*np.sqrt(h/10.);cov=lambda m,z=hb:'%.1f (%.0f to %.0f)'%(100*(np.abs(e)<=z)[m].mean(),*boot(D['day'][m],100.*(np.abs(e)<=z)[m],1000))
    print('  band root of minutes, inside of 100:',' | '.join(f"{n} {cov(m)}" for n,m in (('all',u),('20',G['20']),('40',G['40']),('still',G['still']),('expiry',u&ex),('other',u&~ex),('5 min',u&(h==5)),('10 min',u&(h==10)),('20 min',u&(h==20)))))
    if y=='S':
        t=h==10;print('  band flat 5 rupees, looks after 10 minutes:',' | '.join(f"{n} {cov(m&t,5.)}" for n,m in (('all',u),('20',G['20']),('40',G['40']),('still',G['still']),('expiry',u&ex),('other',u&~ex))),'| all looks 5 to 20 minutes',cov(u,5.))
        q=np.abs(e)*D['qty'];print('  whole position, size of the error in rupees, 50 and 80 of 100, after 10 minutes:',' | '.join(f"{n} {np.percentile(q[m&t],50):.0f} {np.percentile(q[m&t],80):.0f}" for n,m in (('other',u&~ex),('expiry',u&ex))),'| usual quantity',np.median(D['qty'][~ex]),np.median(D['qty'][ex]))
        print('  average error of NEW, up and down, calls and puts (range):')
        for g in ('20','40'):
            for n,m in (('other',~ex),('expiry',ex)):
                print('    ',g,n,' '.join(f"{'call' if c else 'put'} {'up' if s>0 else 'down'} {e[z].mean():+.2f} ({'%+.2f to %+.2f'%tuple(boot(D['day'][z],e[z],500))}) n {z.sum()} |" for c in (True,False) for s in (1,-1) for z in [G[g]&m&(D['call']==c)&(np.sign(x)==s)] if z.sum()>20))
