import pickle,pandas as pd,numpy as np,sys
o=pd.read_pickle('pb.pkl'); hm=lambda s:f"{9+int(s)//3600:02d}:{int(s)%3600//60:02d}:{int(s)%60:02d}"; o['time']=o.trig.map(hm)
# true depth using rebuilt levels but engine's own spot at trigger = ext - d*f*rng
d=np.where(o.rr=='CE',1,-1); sp=o.ext-d*o.f*o.rng
o['ftrue']=(o.r_ext-sp)*d/(o.r_ext-o.r_org).abs()
o['bad']=(o.d_org.abs()>3)|(o.d_ext.abs()>3)
pd.set_option('display.width',250); pd.set_option('display.max_rows',400)
b=o[o.bad]; print(b.groupby(['day','time','rr','org','r_org','ext','r_ext']).agg(f=('f','first'),ftrue=('ftrue','first'),n=('book','size'),books=('book',lambda s:','.join(sorted(s))[:150]),ret=('ret','mean')).round(2).to_string())
a=o[o.book=='apex_edge']; print('apex_edge pullbacks',len(a)); print(a[a.bad|(a.ftrue<.47)|(a.ftrue>.81)|(a.r_fm>.83)][['day','time','rr','strike','org','r_org','ext','r_ext','f','ftrue','r_fm','ret']].round(2).to_string())
g=o[~o.bad]; u=g.drop_duplicates(['day','rr','trig','org','ext']); print('good-level distinct',len(u),'ftrue outside .47-.81:',((u.ftrue<.47)|(u.ftrue>.81)).sum(),'depth>83%',(u.r_fm>.83).sum(),'range<59',((u.r_ext-u.r_org).abs()<59).sum())
print(u[(u.ftrue<.47)|(u.ftrue>.81)|(u.r_fm>.83)|((u.r_ext-u.r_org).abs()<59)][['day','time','rr','org','r_org','ext','r_ext','f','ftrue','r_fm','r_d']].round(2).to_string())
# same impulse traded again
o=o.sort_values(['book','day','trig']); o['pd']=o.groupby(['book','day','rr']).ext.shift(); o['po']=o.groupby(['book','day','rr']).org.shift(); o['pt']=o.groupby(['book','day','rr']).trig.shift(); o['pr']=o.groupby(['book','day','rr']).ret.shift()
s=o[(o.pd.notna())&((o.ext-o.pd).abs()<=10)&((o.trig-o.pt)<2700)]
print('traded again on nearly the same extreme (<=10 pt)',len(s),'rows'); print(s.groupby(['day','time','rr']).agg(ext=('ext','first'),prev=('pd','first'),org=('org','first'),porg=('po','first'),pt=('pt','first'),n=('book','size'),pr=('pr','mean'),ret=('ret','mean')).round(2).to_string())
