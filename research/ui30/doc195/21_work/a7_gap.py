"""Does the present stretch of the gap (forward minus index, against its own recent average) add anything? Fitted by leaving one week out; 'dec' only with the numbers frozen."""
from core import *
from a4_band import simple,FX
import datetime as dt,sys,json
def rows(dec):
    P=pickle.load(open('state.pkl','rb'));c=P['col'];gp=pickle.load(open('gap.pkl','rb'));ds=[d for d in P['days'] if (d>='2026-12-01')==dec];A=[P['R'][d] for d in ds]
    col=lambda k:np.concatenate([np.concatenate([a[:,c.index(k)]]*4) for a in A]);per=lambda k:np.concatenate([np.concatenate([a[:,c.index(f'{k}{h}')] for h in (5,10,15,20)]) for a in A]);H=np.concatenate([np.repeat((5,10,15,20),len(a)) for a in A])
    ok=(col('i')*5+33300+H*60<55200)&np.isfinite(per('mid'))&np.isfinite(col('S'))&np.isfinite(per('S'))&np.isfinite(per('Fs'))&np.isfinite(col('ivo'));return np.concatenate([np.tile(gp[d],(4,1)) for d in ds])[ok]
if __name__=='__main__':
    D=table(False);g=rows(False);assert len(g)==len(D['mid']) and np.nanmax(np.abs(g[:,0]-(D['Fs']-D['S'])))<1e-6;x=D['S1']-D['S'];xf=D['Fs1']-D['Fs'];r=D['real'];G=groups(D,x);u=G['20']|G['40']|G['still'];v=G['20']|G['40'];wk=np.array([dt.date.fromisoformat(d).isocalendar()[1] for d in D['names']])[D['day']]
    print('fit days. stretch = gap now minus its average; size of the stretch, middle and 90 of 100:',[np.round(np.percentile(np.abs(g[:,0]-g[:,k]),[50,90]),1).tolist() for k in (1,2,3)])
    print('one number on the move only: mean size 20+40 %.3f, all three groups %.3f'%(np.abs(r-simple(D,x))[v].mean(),np.abs(r-simple(D,x))[u].mean()))
    for k,n in ((1,'5 min'),(2,'10 min'),(3,'30 min')):
        s=g[:,0]-g[:,k];cv=np.full(len(r),np.nan);ps=[]
        for w in np.unique(wk):
            o=wk!=w;m=u&o;a=np.linalg.lstsq(np.c_[x[m],s[m]],xf[m],rcond=None)[0];cv[~o]=(a[0]*x+a[1]*s)[~o];ps.append(a)
        m=u;a=np.linalg.lstsq(np.c_[x[m],s[m]],xf[m],rcond=None)[0];e=r-simple(D,cv,1.)
        print(f"   average over {n:6s}: move x {a[0]:.3f} {a[1]:+.3f} x stretch | mean size 20+40 {np.abs(e)[v].mean():.3f}, all three groups {np.abs(e)[u].mean():.3f}; 80 of 100 within {np.percentile(np.abs(e)[v&(D['h']==10)],80):.2f} at 10 min (one number only: {np.percentile(np.abs(r-simple(D,x))[v&(D['h']==10)],80):.2f})")
