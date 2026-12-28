"""Fit days only: the 80-in-100 band round the chosen way, four forms; simple formula against full reprice."""
from core import *
import datetime as dt,json
from a2_fit import cut
FX=1.12
def simple(D,x,f=FX,h=None):
    h=D['h'] if h is None else h;z=f*x;return D['delta']*z+.5*D['gamma']*z*z+D['theta']*375/1440*D['k']*h
def scales(D,x):
    q=np.sqrt(D['h']/10.);return {'premium':D['mid']*q,'delta x move':np.maximum(np.abs(D['delta']*x),2.)*q,'vega':D['vega']*q,'plain rupees':q}
if __name__=='__main__':
    D=table(False);r=D['real'];wk=np.array([dt.date.fromisoformat(d).isocalendar()[1] for d in D['names']])[D['day']];out={}
    for y,f in (('S',FX),('Fs',1.)):
        x=D[y+'1']-D[y];G=groups(D,x);u=G['20']|G['40']|G['still'];A=k0(D,x*f);B=simple(D,x,f)
        print('\nmove on',{'S':'the index','Fs':'the forward'}[y],'factor',f,'| full reprice: mean size %.3f, simple formula: %.3f, largest gap between the two %.2f, 99 of 100 within %.2f'%(np.abs(r-A)[u].mean(),np.abs(r-B)[u].mean(),np.abs(A-B)[u].max(),np.percentile(np.abs(A-B)[u],99)))
        e=r-B
        for n,s in scales(D,x).items():
            for split in (False,True):
                parts=[u&D['exp'],u&~D['exp']] if split else [u];sc=np.zeros(len(r));half=np.zeros(len(r));cs=[]
                for m in parts:
                    cs.append(float(np.percentile((np.abs(e)/s)[m],80)))
                    for w in np.unique(wk[m]):
                        o=m&(wk==w);half[o]=np.percentile((np.abs(e)/s)[m&(wk!=w)],80)*s[o]
                sc=2*half+10*np.maximum(np.abs(e)-half,0);cov=lambda q:100*np.mean((np.abs(e)<=half)[q])
                print(f"  {n:13s} {'expiry apart' if split else 'one number  '} score {sc[u].mean():6.2f} inside {cov(u):4.1f} | 20 {cov(G['20']):4.1f} 40 {cov(G['40']):4.1f} still {cov(G['still']):4.1f} | expiry {cov(u&D['exp']):4.1f} other {cov(u&~D['exp']):4.1f} | 5 min {cov(u&(D['h']==5)):4.1f} 20 min {cov(u&(D['h']==20)):4.1f} | number {np.round(cs,4).tolist()}")
                out[f'{y}|{n}|{split}']=cs
        for ex in (False,True):
            for g in ('still','20','40'):
                for hh in (5,10,20):
                    m=G[g]&(D['exp']==ex)&(D['h']==hh);q=np.percentile(e[m],[10,50,90]);p=np.percentile((e*D['qty'])[m],[10,50,90]);print(f"    {'expiry' if ex else 'other '} {g:5s} {hh:2d} min n {m.sum():5d}  10/50/90 of the error, Rs a unit {q[0]:+6.2f} {q[1]:+6.2f} {q[2]:+6.2f}   full position {p[0]:+7.0f} {p[1]:+7.0f} {p[2]:+7.0f}")
    json.dump(out,open('band.json','w'),indent=1)
