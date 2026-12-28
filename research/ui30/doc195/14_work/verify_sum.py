from lib import *
v=pd.read_csv(H+'visits_1.csv'); q=pd.concat([pd.read_csv(H+f'verify_{k}.csv') for k in (0,20)]).set_index('i'); v=v.join(q)
v.to_csv(H+'visits_checked.csv',index=False)
L=v.label; s=v[L.str.contains('swing')].copy(); s['dw']=s.sw_diff/s.w; s['dp']=100*s.sw_diff/s.level
print('swing observations',len(s),'no pivot at all before',int(s.sw_diff.isna().sum()))
for t in (0.001,0.051,0.101,0.151,0.251,0.501): print(f'nearest pivot known before the purchase within {t:.2f}:',int((s.sw_diff<=t).sum()),round(100*(s.sw_diff<=t).mean(),1),'%')
print('distance in widths quantiles',s.dw.quantile([.5,.9,.95,.99,1]).round(3).to_dict())
far=s[~(s.dw<=1)]; print('no known pivot within one width',len(far),'of these a later-confirmed pivot within 0.05:',int((far.sw_later_diff<=.051).sum()))
unk=s[(s.sw_diff>.051)|s.sw_diff.isna()]; print('not matched to 0.05 before; matched to 0.05 only by a later pivot',int((unk.sw_later_diff<=.051).sum()), 'nearer to a later pivot than to a known one', int((unk.sw_later_diff<unk.sw_diff.fillna(9e9)).sum()))
print('price really traded before (within 0.05)',int((s.traded<=.051).sum()),'of',len(s))
print('age since known, s',s.sw_known_age.describe(percentiles=[.05,.25,.5,.75]).round(0).to_dict(),'under 300 s',int((s.sw_known_age<300).sum()))
d=v[L.str.contains('day ')]; print('\nday extremes',len(d),'true to 0.05',int((d.day_off.abs()<=.051).sum()),'off by more than one width',int((d.day_off>d.w).sum()),'off by more than 1 %',int((d.day_off>.01*d.level).sum()),'negative (engine saw more)',int((d.day_off<-.051).sum()))
x=d[d.day_off>.01*d.level]; print(x.groupby('day').agg(n=('sec','size'),first=('sec','min'),off=('day_off','max')).to_string())
o=v[L.str.contains('OR ')]; print('\nOR',len(o),'true to 0.05',int((o.or_off.abs()<=.051).sum()),'off >1 width',int((o.or_off>o.w).sum()),'days',o[o.or_off>o.w].day.value_counts().to_dict())
