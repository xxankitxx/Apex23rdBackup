# Q1, Q2: every account trade against its source trade
import pickle,collections as C,sys,os
os.environ['APEX_PORT']='9880'; sys.path.insert(0,'D:/ApexOptions')
from apex import config
from apex.engine.summit_entry import fees
X=pickle.load(open('ex.pkl','rb')); LOT=65
tot=C.Counter(); live=C.Counter(); odd=[]; idle=[]; rows=[]
for d,D in X.items():
    B=D['books']
    for n,b in B.items():
        if not n.startswith(('conductor','trial_')): continue
        cap=100000.0
        for t in b['trades']:
            c=live if n=='conductor' else tot
            c['trades']+=1
            s=[x for x in B.get(t.get('src'),{}).get('trades',[]) if x['key']==t['key'] and abs(x['t_in']-t['t_in'])<0.01]
            tag=[]
            if t.get('adjustment'): tag.append('recovery')
            if not s: tag.append('NO SOURCE')
            else:
                s=s[0]
                if abs(s['entry']-t['entry'])>1e-6: tag.append('buy price differs')
                if abs(s['t_out']-t['t_out'])>0.01: tag.append('sale time differs')
                elif abs(s['exit']-t['exit'])>1e-6: tag.append('sale price differs')
            px=t.get('fill_entry',t['entry']); q=t['qty']; true=t.get('true_fill')
            fit=lambda l:l*LOT*px+(fees(l*LOT,l*LOT*px,True,d) if true else 0)<=cap+1e-6
            if not fit(q//LOT): tag.append('OVERSPENT')
            if fit(q//LOT+1): tag.append('UNDERSIZED')
            idle.append((cap-q*px)/cap*100)
            net=t['net_rs'] if true else t['pnl_rs']
            if abs(cap+net-t['capital_after'])>0.02: tag.append('capital chain')
            cap=t['capital_after']
            for g in tag: c[g]+=1
            if tag: odd.append((d,n,t.get('src'),t['key'][-19:],t.get('time_in'),t.get('time_out'),t['entry'],t['exit'],(s['exit'],round(s['t_out']-t['t_out'],1)) if s else None,t['reason'][:50],t['ret_pct'],tag))
        if b['pos']: print('OPEN AT CLOSE',d,n)
        if b['owner']: print('OWNER LEFT',d,n,b['owner'].get('book'))
print('live',dict(live)); print('shadows',dict(tot)); 
import numpy as np; print('idle cash % median, p95, max',np.percentile(idle,[50,95,100]).round(2))
print('live odd'); [print(o) for o in odd if o[1]=='conductor']
print('shadow odd by reason'); print(C.Counter((o[1],o[9][:28],str(o[11])) for o in odd if o[1]!='conductor').most_common(45))
print('NO SOURCE'); [print(o) for o in odd if 'NO SOURCE' in o[11]][:40]
