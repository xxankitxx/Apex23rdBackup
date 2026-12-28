"""The real contracts during their own trades: what the middle price did against each way."""
from core import *
from a4_band import simple,FX
import sys,pandas as pd
C=['lab','i','z','rr','K','exp','mid','bid','ask','S','F','Fs','T','k','iv','ivo','delta','gamma','theta','vega','beta','drift','h','mid1','bid1','ask1','S1','F1','Fs1','pair','acct','books','FL','ivoL']
def fee(q,v,buy):return 1.18*(20*np.ceil(q/1755)+.0003563*v)+v*(.00003 if buy else .0015)
def get(dec):
    o=pickle.load(open('trades_x.pkl','rb'));A=[];dy=[]
    for n,d in enumerate(o):
        if (d>='2026-12-01')==dec and len(o[d]['rows']):A.append(o[d]['rows']);dy.append(np.full(len(o[d]['rows']),n))
    A=np.concatenate(A);D={k:A[:,n] for n,k in enumerate(C)};D['day']=np.concatenate(dy);D['call']=D['rr']==0;D['exp']=D['exp']==1;D['qty']=np.floor(1e5/(65*D['ask']))*65;D['real']=D['mid1']-D['mid'];return D
if __name__=='__main__':
    dec=len(sys.argv)>1 and sys.argv[1]=='dec';g=pd.read_pickle('purch.pkl');g=g[(g.day>='2026-12-01')==dec];life=(g.t_out-g.t_in)/60;print('DAYS','December' if dec else 'Oct+Nov','| purchases',len(g),'| that lasted 5 minutes or more',int((life>=5).sum()),'| of the pair',int(((life>=5)&g.pair).sum()),'of',int(g.pair.sum()))
    D=get(dec);r=D['real'];x=D['S1']-D['S'];xf=D['Fs1']-D['Fs'];W=ways(D,x);W['K0']=k0(D,x);W['NEW 1.12']=simple(D,x);Wf=ways(D,xf);Wf['K0']=k0(D,xf);keep=['a delta','b +gamma','c1 +decay calendar','c2 +decay engine','d page','NEW 1.12']
    print('error = real minus said, rupees a unit: average [mean size]; the last pair: whole position in rupees for the new way')
    for lab in (20,40,0):
        for ex in (False,True):
            for up in ((1,-1) if lab else (0,)):
                for c in (True,False):
                    m=(D['lab']==lab)&(D['exp']==ex)&(D['call']==c)&((np.sign(x)==up)|(up==0))
                    if m.sum()<5:continue
                    print(f"  {'expiry' if ex else 'other '} {'+' if up>0 else '-' if up<0 else ' '}{lab:<3d}{'call' if c else 'put '} n {m.sum():4d} d {len(np.unique(D['day'][m])):2d} real {r[m].mean():+6.2f} | "+' '.join(f"{k.split()[0]} {np.mean((r-W[k])[m]):+5.2f}[{np.mean(np.abs(r-W[k])[m]):4.2f}]" for k in keep)+f" | {np.mean(((r-W['NEW 1.12'])*D['qty'])[m]):+6.0f} [{np.mean(np.abs((r-W['NEW 1.12'])*D['qty'])[m]):5.0f}]")
    for n,m in (('all looks of 20 and 40',D['lab']>0),('  other days',(D['lab']>0)&~D['exp']),('  expiry days',(D['lab']>0)&D['exp']),('  the pair',(D['lab']>0)&(D['pair']==1)),('  the account',(D['lab']>0)&(D['acct']==1))):
        if not m.any():continue
        print(f"{n} (n {m.sum()}, days {len(np.unique(D['day'][m]))}) mean size on the index: "+' '.join(f"{k.split()[0]} {np.abs(r-W[k])[m].mean():.2f}" for k in W)+' | on the forward: '+' '.join(f"{k.split()[0]} {np.abs(r-Wf[k])[m].mean():.2f}" for k in Wf))
        hb=4.65*np.sqrt(D['h']/10);e=r-W['NEW 1.12'];lo,hi=boot(D['day'][m],100.*(np.abs(e)<=hb)[m],1000);print(f"     inside the band of 4.65 rupees x root of (minutes/10): {100*(np.abs(e)<=hb)[m].mean():.1f} % ({lo:.0f} to {hi:.0f})")
