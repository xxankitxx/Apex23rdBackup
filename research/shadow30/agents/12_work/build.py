"""Re-run the unchanged Gen2 on the per-second tapes. py build.py start stop -> sig_<day>.csv rows"""
import os,sys,math
W='D:/ApexOptions/research/shadow30/agents/12_work/'; os.environ['APEX_PORT']='9820'; os.environ['APEX_DATA']=W+'data'
sys.path.insert(0,'D:/ApexOptions'); import numpy as np,pandas as pd,re
import importlib.util
sp=importlib.util.spec_from_file_location('g2','D:/ApexOptions/apex/engine/gen2.py'); g2=importlib.util.module_from_spec(sp); sp.loader.exec_module(g2)
class Fast(g2.Gen2):            # same answers, start the backward search where a one-a-second clock puts it
    def _k(self,s,t):
        k=max(0,len(t)-1-int(math.ceil(s))-1); now=t[-1]
        if not now-t[k]>=s-1e-9: return None
        while k+1<len(t) and now-t[k+1]>=s-1e-9: k+=1
        return k
    def _ctl_px(self,now,mid,j60,name,attr):
        if name=='ctl_price': return       # same signals as ctl_price_ind (checked on 3 days: equal counts)
        n=len(self.mid); lo=hi=mid
        for k in range(n-1,j60-1,-1):
            v=self.mid[k]
            if v<lo: lo=v
            elif v>hi: hi=v
        if hi-lo<8: return
        super()._ctl_px(now,mid,j60,name,attr)
    def _ago(self,s): return self._k(s,self.t)
    def _hw_ret(self,s):
        hw=self.hw; now=hw[-1][0]; k=max(0,len(hw)-1-int(math.ceil(s))-1)
        if not now-hw[k][0]>=s-1e-9: return None
        while k+1<len(hw) and now-hw[k+1][0]>=s-1e-9: k+=1
        c=hw[-1][1]; o=hw[k][1]
        return [100.0*(x/y-1.0) if (x==x and y==y and x>0 and y>0) else None for x,y in zip(c,o)]
F='D:/ApexOptions/data/research/fastlab/'; days=sorted(f[:10] for f in os.listdir(F) if f.endswith('.npz'))
a,b=int(sys.argv[1]),int(sys.argv[2])
for d in days[a:b]:
    z=np.load(F+d+'.npz',allow_pickle=True); G=Fast(); f=z['fmid']; bq,aq,v=z['fbq'],z['faq'],z['fvol']; hw=z['hw'].astype(float); w,g=z['w'],z['g']; lag=z['lag']; T=int(z['t_open']); R=[]
    dl=f.copy(); 
    for i in range(len(f)):
        m=float(f[i])
        if not np.isfinite(m) or not np.isfinite(v[i]): 
            continue
        n0=dict(G.n_sig)
        G.update(float(T+i),m-.25,m+.25,float(m),float(v[i]),float(bq[i]) if bq[i]>0 else 1.,float(aq[i]) if aq[i]>0 else 1.,hw[i].tolist(),w,g,ok=not(lag[i]>10),q_age=0.)
        for n in g2.NAMES:
            if G.n_sig[n]!=n0[n]:
                s=G.sig[n]; y=s['why']; st=np.nan
                q=re.findall(r'[-+]?\d+\.?\d*',y)
                if n in('ctl_price','ctl_price_ind'): st=abs(float(re.search(r'move ([-+\d.]+)',y)[1]))
                elif n=='ctl_mr': st=abs(float(re.search(r'move ([-+\d.]+)',y)[1]))
                elif n=='ctl_flow': st=abs(float(re.search(r'imbalance ([-+\d.]+)',y)[1]))
                elif n=='n02_relax': st=s['i_peak']
                elif n in('n01_rev','n01_rel'): st=abs(s['exp'])
                elif n=='n06_lead': st=abs(float(re.search(r'\(([-+\d.]+) %',y)[1]))
                elif n=='ctl_breadth': st=float(re.match(r'(\d+)%',y)[1])
                R.append((d,n,i,s['dir'],st,s['tp'],s['sl'],s['hold'],s.get('stop_px'),s.get('i_sign'),s.get('i_peak'),s.get('lead')))
    pd.DataFrame(R,columns='day name i dir st tp sl hold stop_px i_sign i_peak lead'.split()).to_csv(W+f'data/sig_{d}.csv',index=False)
    print(d,len(f),dict(G.n_sig),flush=True)
