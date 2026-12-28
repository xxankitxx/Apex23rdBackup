import json,glob,pandas as pd
BK='s01_transmit s01_ctl_cash s01_ctl_sfut s03_recruit p02_clock p02_top1 p02_ctl_mom p05_adaptive'.split()
R=[]
for f in sorted(glob.glob('D:/ApexOptions/data/paper/2026-1[012]-??.json')):
    day=f[-15:-5]; d=json.load(open(f,encoding='utf-8'))
    for b in BK:
        for r in (d.get(b) or {}).get('trades') or []:
            e=r.get('edge_in') or {}; s=r.get('signal') or {}; adv=r.get('advisors') or {}
            o=dict(day=day,book=b,t_in=r['t_in'],strike=r['strike'],rr=r['rr'],why=r.get('why'),delta=r.get('delta_in'),spot_in=r.get('spot_in'),fut_in=r.get('fut_in'),dte=r.get('dte_in'),reason2=r.get('reason'))
            for k in('basis_dev','iv_atm','iv_chg5','rv15','iv_rv','fut_imb5','fut_ofi60','v_min30','imp_with'): o[k]=e.get(k)
            for k in('r15','z','S','trend30','range5'): o['sg_'+k]=s.get(k)
            R.append(o)
x=pd.DataFrame(R); x.to_pickle('rec.pkl'); print(x.groupby('book').size()); print(x.iloc[0].to_dict())
