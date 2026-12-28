import pickle,re,numpy as np,pandas as pd
T=[t for t in pickle.load(open('tr.pkl','rb')) if re.match(r'^(m\d|gap|futures_only)',t['book'])]
rows=[]
for t in T:
    s=t['signal_trig'] or t['signal'] or {}; w=t['why'] or ''; m=re.search(r'futures z (-?[\d.]+), synchrony (\d+)%.*?(\d+) pts since onset',w)
    rows.append(dict(day=t['day'],book=t['book'],rr=t['rr'],t=t['trigger_t'] or t['t_in'],trig=bool(t['signal_trig']),r15=s.get('r15'),z=s.get('z'),sg=s.get('sigma15'),S=s.get('S'),Sn=s.get('S_novol'),tr=s.get('trend30'),reg=s.get('regime'),rd=s.get('regime_dir'),ivr=s.get('iv_rise'),moved=float(m.group(3)) if m else np.nan,wz=float(m.group(1)) if m else np.nan,wS=float(m.group(2))/100 if m else np.nan,ret=t['ret_pct'],why=w,sc=t['reason'],late=bool(t['late_entry'])))
o=pd.DataFrame(rows); o.to_pickle('dom.pkl'); pd.set_option('display.width',230); pd.set_option('display.max_colwidth',120)
o=o[o.day>='2026-10-21']
M={b:(float(b[1:4]),float(re.search(r's([\d.]+)',b).group(1))) for b in o.book.unique() if b[0]=='m'}; M.update({b:(1.,.4) for b in o.book.unique() if b.startswith('gap')}); M['futures_only']=(2.,0.)
o['ms']=o.book.map(lambda b:M[b][0]); o['ss']=o.book.map(lambda b:M[b][1])
x=o[o.trig]; print('with trigger photo',len(x),'of',len(o),x.day.min())
sv=np.where(x.book.str.contains('novol'),x.Sn,x.S)
print('z below m*',(x.z<x.ms-.01).sum(),'| r15<15',(x.r15<14.99).sum(),'| S below',(sv<x.ss-.006).sum(),'| moved>3 sigma',(x.moved>3*x.sg+.51).sum(),'| trend',((x.book=='m2.0_s0.5_trend')&(x.tr<19.9)).sum(),'| iv>1.5',(x.ivr>1.51).sum(), '| regime other way',((x.rd.notna())&(x.reg.isin(['DIRECTIONAL','BREAKOUT']))&(x.rd!=np.where(x.rr=='CE',1,-1))&(x.book!='futures_only')).sum())
f=o[(o.book=='futures_only')]; print('sigma15 at futures_only trades',f.sg.describe().round(2).to_dict()); 
for a,b in(('2026-10-21','2026-12-10'),('2026-12-11','2026-12-24')):
    q=f[(f.day>=a)&(f.day<=b)]; print(a,b,len(q),'median sigma',q.sg.median(),'share sigma<=6 (m* dead for all three):',round((q.sg<=6).mean(),2),'<=7.5 (m 1.5=2.0):',round((q.sg<=7.5).mean(),2),'share sigma=5 floor',round((q.sg<=5.01).mean(),2),'moved median',q.moved.median(),'moved<15:',round((q.moved<15).mean(),2))
print(f.groupby(pd.cut(f.sg,[0,5.01,6,7.5,10,99])).agg(n=('ret','size'),mv=('moved','median'),r15=('r15','median')))
b=['m1.5_s0.4','m2.0_s0.4','m2.5_s0.4']; 
key=lambda q:set(zip(q.day,q.rr,(q.t/3).astype(int)))
for s in('0.4','0.5','0.6'):
    k=[key(o[o.book==f'm{m}_s{s}']) for m in('1.5','2.0','2.5')]; print(s,[len(i) for i in k],'1.5&2.0',len(k[0]&k[1]),'2.0&2.5',len(k[1]&k[2]),'in 1.5 not 2.0',len(k[0]-k[1]),'2.0 not 2.5',len(k[1]-k[2]))
print('regime at futures_only vs champion trades'); print(f.reg.value_counts().to_dict())
d=pd.Series(np.where(f.rr=='CE',1,-1),index=f.index); g=f.reg.isin(['WARMING','UNCERTAIN','RANGE','COMPRESSION','EXHAUSTION'])|(f.reg.isin(['DIRECTIONAL','BREAKOUT'])&f.rd.notna()&(f.rd!=d))
print('futures_only trades the regime gate would have refused:',g.sum(),len(f),'ret',f[g].ret.mean(),'other',f[~g].ret.mean())
