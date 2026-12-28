import numpy as np,pickle,pandas as pd,sys
T=pd.DataFrame([{k:t[k] for k in('day','book','rr','strike','t_in','t_out','trigger_t','ep_type','ret_pct','reason','pb','gt_ratio','edge_trig')} for t in pickle.load(open('tr.pkl','rb'))])
hm=lambda s:f"{9+int(s)//3600:02d}:{int(s)%3600//60:02d}:{int(s)%60:02d}"; sec=lambda t:(int(t[:2])-9)*3600+int(t[3:5])*60+int(t[6:8])
for day,t in [('2026-10-28','09:59:40'),('2026-10-29','09:31:16'),('2026-11-02','12:00:07'),('2026-11-11','09:25:00'),('2026-11-11','09:55:50'),('2026-11-11','12:56:44'),('2026-11-13','10:57:21'),('2026-11-18','10:19:18'),('2026-11-18','11:12:58'),('2026-11-18','11:33:05'),('2026-11-25','10:03:54'),('2026-12-04','09:25:00'),('2026-12-09','12:05:24')]:
    z=np.load(f'c/{day}.npz'); b=int(z['base']); i=sec(t); 
    print('==',day,t,'d',z['d'][i],'org',round(z['org'][i],1),'@',hm(z['th'][i] if z['d'][i]<0 else z['tl'][i]),'ext',round(z['ext'][i],1),'@',hm(z['et'][i]),'sp',round(z['sp'][i],1),'pbx',round(z['pbx'][i],1),'range_on',z['ro'][i],'max age last 45m',np.nanmax(z['age'][max(900,i-2700):i+1]),'age>5 secs',int((z['age'][max(900,i-2700):i+1]>5).sum()))
    g=T[(T.day==day)&T.book.isin(['spot_pb45','spot_dual','spot_dual_rg','spot_dual_lvl','lvl_trail','edge_bracket_only'])]
    for r in g.itertuples():
        a,c=r.t_in-b,r.t_out-b
        if a<i+900 and c>i-900: print('   ',r.book,r.rr,hm(a),hm(c),r.reason[:30],r.ret_pct, r.pb and (r.pb['origin'],r.pb['ext_px']))
