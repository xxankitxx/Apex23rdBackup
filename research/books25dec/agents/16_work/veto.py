import pickle,re,sys,numpy as np,pandas as pd,os
sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B
T=[t for t in pickle.load(open('tr.pkl','rb'))]; hm=lambda s:f"{9+int(s)//3600:02d}:{int(s)%3600//60:02d}:{int(s)%60:02d}"
rows=[];mom=[];fl=[]
days=set(f[:10] for f in os.listdir('c')); T.sort(key=lambda t:(t['day'],t['book'],t['t_in']))
C=None; prev={}
for t in T:
    b=t['book']; 
    if t['day'] not in days: continue
    if C is None or C[0]!=t['day']: D=B.day(t['day']); C=(t['day'],D,np.load(f"c/{t['day']}.npz")); Z={k:C[2][k] for k in('sp','th','tl','et','d')}
    D=C[1]; i=int((t['trigger_t'] or t['t_in'])-D.base); key=f"NIFTY|OPT|{t['expiry']}|{int(t['strike'])}|{t['rr']}"; k=D.ix.get(key)
    if k is None: continue
    mid=(D.bid[k]+D.ask[k])/2; bad=~(D.bid[k]>0)|~(D.ask[k]>=D.bid[k]); mid=np.where(bad,D.ltp[k],mid)
    if b.startswith(('t28_','lvl_trail')):
        hi=np.nanmax(mid[max(0,i-300):i]) if i>300 else np.nan; now=mid[i-1]; d=1 if t['rr']=='CE' else -1
        dur=abs(int(Z['th'][i])-int(Z['tl'][i]))
        ob=[D.askq[k][i]]
        rows.append(dict(day=t['day'],time=hm(i),i=i,book=b,rr=t['rr'],strike=t['strike'],ep=t['ep_type'],under=100*(now/hi-1),dur=dur,delta=abs(t['delta_in'] or np.nan),dte0=t['expiry']==t['day'],rng15=np.nanmax(Z['sp'][i-900:i])-np.nanmin(Z['sp'][max(0,i-900):i]) if i>900 else np.nan,ret=t['ret_pct']))
    if b=='premium_momentum':
        m=re.search(r'(CE|PE) leg of (\d+) up ([\d.]+) pts',t['why']); c=float(m.group(3)); 
        chg=[mid[j]-mid[j-300] for j in range(i-2,i+2)]; 
        ok=int(m.group(2))==int(t['strike']); oth=D.ix.get(key[:-2]+('PE' if t['rr']=='CE' else 'CE')); s=np.nan
        if oth is not None:
            m2=(D.bid[oth]+D.ask[oth])/2; s=mid[i]+m2[i]
        mom.append(dict(day=t['day'],time=hm(i),i=i,rr=t['rr'],strike=t['strike'],said=c,tape=min(chg,key=lambda v:abs(v-c)),thr=max(4,.06*s) if s==s else np.nan,ok=ok,delta=abs(t['delta_in'] or np.nan),ret=t['ret_pct']))
    if t['ep_type']=='SPOT-RETEST-FILL' or b in('t28_fill','t28_core_fill','t28_all','t28_d46_fill'):
        m=re.search(r'12-min (?:high|low) ([\d.]+)',t['why'] or ''); d=1 if t['rr']=='CE' else -1; p=prev.get((b,t['day']))
        if m and p and p['d']==d: fl.append(dict(day=t['day'],time=hm(i),book=b,rr=t['rr'],L=float(m.group(1)),pbest=p['best'],pfill=p['fill'],mins=(i-p['o'])/60,viol=(float(m.group(1))-p['best'])*d< -1.5,ret=t['ret_pct'],ep=t['ep_type']))
        a,o=int(t['t_in']-D.base),int((t['t_out'] or t['t_in'])-D.base); s=Z['sp'][a:o+1]; prev[(b,t['day'])]=dict(d=d,best=np.nanmax(s) if d>0 else np.nanmin(s),fill=t['ep_type']=='SPOT-RETEST-FILL',o=o)
pickle.dump((pd.DataFrame(rows),pd.DataFrame(mom),pd.DataFrame(fl)),open('veto.pkl','wb')); print('ok')
