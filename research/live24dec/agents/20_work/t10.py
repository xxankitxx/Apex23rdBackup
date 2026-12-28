"""Report 12: does 'the trade would not exist' depend on WHICH early forward is called the open? Edges with the forward of second 0-60. Then all band breaks of 9 and 23 Dec under the index open and the true open."""
import json,numpy as np,glob
J=json.load(open('D:/ApexOptions/data/learning/noise_band.json'));Tr=json.load(open('../12_work/trades.json'))
for d in('2026-12-09','2026-12-23'):
    z=np.load(f'D:/ApexOptions/data/research/fastlab/{d}.npz',allow_pickle=True);f=z['fwd'].astype(float);sp=np.load(f'D:/ApexOptions/research/reprice7dec/out/spot_{d}.npz')['spot'].astype(float);sp[sp<=0]=np.nan;n=min(len(f),len(sp));f=f[:n];sp=sp[:n];B=J['days'].get(d);pc=B['pc'];pr=B['prof']
    fs=f.copy();p=np.nan
    for i,x in enumerate(f):
        if x==x:p=x if p!=p else p+(x-p)/5
        fs[i]=p
    c=[(k,f[k]) for k in(1,2,3,5,7,10,15,20,30,45,60) if np.isfinite(f[k])];print(d,'pc',pc,'forwards',[(k,round(float(v),1)) for k,v in c],'median of first minute %.1f'%np.nanmedian(f[:60]),'basis then %.1f'%np.nanmedian(f[:60]-sp[:60]))
    for t in[t for t in Tr if t['day']==d]:
        m=int(t['trigger_time'][:2])*60+int(t['trigger_time'][3:5])-555;v=int(t['why'].split(': ')[1].split()[0]);need=v/(1+pr[m]);
        print('  ',t['time_in'],t['rr'],round(t['ret_pct'],1),'reading',v,'exists if the open is below %.1f'%need,'(pc allows: %s)'%(pc<need),'| exists with forward at',[k for k,q in c if max(q,pc)*(1+pr[m])<v],'| not at',[k for k,q in c if max(q,pc)*(1+pr[m])>=v])
    for nm,op in(('index open',sp[np.isfinite(sp)][0]),('first forward',f[np.isfinite(f)][0]),('median forward of minute 1',np.nanmedian(f[:60]))):
        st=0;o=[]
        for m in range(5,345):
            q=fs[60*(m+1)-1];s=1 if q>max(op,pc)*(1+pr[m]) else -1 if q<min(op,pc)*(1-pr[m]) else 0
            if s and s!=st:o.append(('%02d:%02d'%((555+m+1)//60,(555+m+1)%60),'CE' if s>0 else 'PE'))
            st=s
        print('   breaks with',nm,round(float(op),1),o)
for g in sorted(glob.glob('D:/ApexOptions/data/paper/2026-12-09.json')+glob.glob('D:/ApexOptions/data/paper/2026-12-23.json')):
    x=json.load(open(g,encoding='utf8'));print(g[-15:],{b:[(t['time_in'],round(t['ret_pct'],1)) for t in v['trades'] if t.get('src')=='noise_brk'] for b,v in x.items() if b in('conductor','conductor_p4','trial_summit','conductor_s17')})
