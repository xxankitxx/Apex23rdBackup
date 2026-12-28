import sys; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B, json, numpy as np, collections
c=collections.Counter()
for d in B.days():
    try: j=json.load(open(f'D:/ApexOptions/data/paper/{d}.json',encoding='utf-8'))
    except Exception as e: print(d,e); continue
    D=B.day(d) if 0 else None
    z=np.load(B.H+f'px/{d}.npz'); ks={str(k) for k in z['keys']}
    for t in (j.get('spot_orb45') or {}).get('trades',[]):
        nb=[(o, f"NIFTY|OPT|{t['expiry']}|{int(t['strike']+o)}|{t['rr']}" in ks) for o in(-100,-50,0,50,100)]
        fe=t.get('fill_ev') or {}
        print(d,t['time_in'],t['rr'],int(t['strike']),'d',t.get('delta_in'),'trigltp',t.get('trigger_ltp'),'entry',t['entry'],t.get('entry_bid'),t.get('entry_ask'),'delay',t.get('fill_delay_s'),'slip',t.get('fill_slip'),'spot',t.get('spot_in'),t['why'][5:14],t['why'][-8:],[int(b) for _,b in nb], str(fe)[:260] if d>'2026-12-20' else '')
