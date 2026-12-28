"""Two ways of holding the volatility; the bid against the middle price; how often a right move still leaves the position under water."""
from core import *
from a4_band import simple,FX
import sys
def fee(q,v,buy):return 1.18*(20*np.ceil(q/1755)+.0003563*v)+v*(.00003 if buy else .0015)
if __name__=='__main__':
    dec=len(sys.argv)>1 and sys.argv[1]=='dec';sl=pickle.load(open('slope.pkl','rb'));P=pickle.load(open('state.pkl','rb'))
    src=[]                                                          # slopes in the same order as table()
    for n,d in enumerate(P['days']):
        if (d>='2026-12-01')==dec:src+=[sl[d]]*4
    raw=np.concatenate(src)
    D=table(dec)
    # rebuild table()'s own row filter for the slopes
    A=[P['R'][d] for d in P['days'] if (d>='2026-12-01')==dec];c=P['col'];col=lambda k:np.concatenate([np.concatenate([a[:,c.index(k)]]*4) for a in A]);per=lambda k:np.concatenate([np.concatenate([a[:,c.index(f'{k}{h}')] for h in (5,10,15,20)]) for a in A]);H=np.concatenate([np.repeat((5,10,15,20),len(a)) for a in A])
    ok=(col('i')*5+33300+H*60<55200)&np.isfinite(per('mid'))&np.isfinite(col('S'))&np.isfinite(per('S'))&np.isfinite(per('Fs'))&np.isfinite(col('ivo'));s=raw[ok];assert len(s)==len(D['mid'])
    r=D['real'];xs,xf=D['S1']-D['S'],D['Fs1']-D['Fs'];ex=D['exp'];G=groups(D,xf);print('DAYS','December' if dec else 'Oct+Nov')
    print('1. volatility of the strike kept (sticky strike) or taken from the smile as it slides with Nifty (moving smile); move on the forward')
    fin=np.isfinite(s);k_=k0(D,xf);m_=k0(D,xf,np.where(fin,-s,0.))
    for g in ('20','40'):
        for n,m in (('other',~ex),('expiry',ex)):
            q=G[g]&m&fin;print(f"   {g} {n:6s} n {q.sum():5d} mean size: kept {np.abs(r-k_)[q].mean():.2f}  half way {np.abs(r-k0(D,xf,np.where(fin,-s/2,0.)))[q].mean():.2f}  moving {np.abs(r-m_)[q].mean():.2f} | average error kept {(r-k_)[q].mean():+.2f} moving {(r-m_)[q].mean():+.2f} | the two apart by: middle {np.median(np.abs(k_-m_)[q]):.2f}, 90 of 100 under {np.percentile(np.abs(k_-m_)[q],90):.2f}")
    print('2. bid against middle price, looks with an index move of about 20 or 40');G=groups(D,xs);u=G['20']|G['40'];db=D['bid1']-D['bid'];sp=D['ask']-D['bid'];sp1=D['ask1']-D['bid1']
    for n,m in (('other',~ex),('expiry',ex)):
        q=u&m;print(f"   {n:6s} spread at the start: middle {np.median(sp[q]):.2f}, 90 of 100 under {np.percentile(sp[q],90):.2f} | bid change minus middle change: average {(db-r)[q].mean():+.3f}, 10 to 90 {np.percentile((db-r)[q],10):+.2f} to {np.percentile((db-r)[q],90):+.2f} | spread after minus before {np.mean((sp1-sp)[q]):+.3f}")
    print('3. bought all-in at the ask, sold at the bid after charges: Nifty (index) went the right way, share still not in profit')
    Q=D['qty'];cost=D['ask']*Q;net=D['bid1']*Q-fee(Q,D['bid1']*Q,False)-cost-fee(Q,cost,True);nv=(D['mid']+k_-sp1/2);nk=nv*Q-fee(Q,nv*Q,False)-cost-fee(Q,cost,True);rt=np.where(D['call'],1,-1)*xs
    for g,lo,hi in (('about 5 to 10',5,10),('about 20',15,25),('about 40',35,45)):
        for n,m in (('other',~ex),('expiry',ex)):
            q=m&(rt>=lo)&(rt<=hi);v=(net[q]<=0).mean()*100;a,b=boot(D['day'][q],100.*(net[q]<=0),1000);print(f"   {g:14s} {n:6s} n {q.sum():5d} not in profit {v:4.1f} % ({a:.0f} to {b:.0f}); with the volatility kept as it was {100*(nk[q]<=0).mean():4.1f} % | net Rs: 10,50,90 {np.percentile(net[q],[10,50,90]).round()}")
    print('4. index points needed in 10 minutes for the all-in position to show, after charges (plain formula with 1.12)')
    one=D['h']==10;sgn=np.where(D['call'],1.,-1.);X=np.arange(0,301,1.)
    be={}
    for t in (0,10,20,30):
        need=np.full(len(r),np.nan);j=np.where(one)[0][::7];Dj={k:(v[j] if isinstance(v,np.ndarray) and len(v)==len(r) else v) for k,v in D.items()}
        got=np.full(len(j),np.nan)
        for x in X:
            nb=Dj['bid']+simple(Dj,sgn[j]*x,FX,10.);nt=nb*Dj['qty']-fee(Dj['qty'],nb*Dj['qty'],False)-Dj['ask']*Dj['qty']-fee(Dj['qty'],Dj['ask']*Dj['qty'],True);h_=np.isnan(got)&(100*nt/(Dj['ask']*Dj['qty'])>=t);got[h_]=x
        rj=rt[j]
        for n,m in (('other',~Dj['exp']),('expiry',Dj['exp'])):print(f"   +{t:2d} % {n:6s} points needed 10,50,90: {np.nanpercentile(got[m],[10,50,90]).round()}   Nifty was that far the right way after 10 minutes in {100*np.mean(rj[m]>=got[m]):.1f} % of random moments")
