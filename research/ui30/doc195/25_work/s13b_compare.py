"""Agent 25: my own count of every different trade against agent 06's table, trade by trade, on the days I counted."""
import hdr, sys, glob, numpy as np, pandas as pd
sys.stdout.reconfigure(encoding='utf-8'); M=pd.concat([pd.read_pickle(f) for f in sorted(glob.glob('all_*.pkl'))]); days=sorted(M.day.unique())
D=pd.read_pickle('D:/ApexOptions/research/ui30/doc195/06_work/D.pkl.gz'); D['day']=D.day.astype(str); D['key']=D.key.astype(str); D=D[D.day.isin(days)].copy(); D['end']=D.t_out.fillna(D.hold_s); D=D.drop_duplicates(['day','key','t_in','end']); s=D[D.st=='seen']; m=M[M.hi.notna()]
c=lambda x,h,b: (len(x),int((x.res<0).sum()),int(((x.res<0)&(x[b]<=0)).sum()),int(((x.res<0)&(x[h].round(5)>=5)).sum()))
print('days',len(days),days[0],'to',days[-1],'| different trades mine',len(M),'his',len(D)); print('with quotes, lost, never above cost, 5 % up and lost: mine',c(m,'hi','best'),'his',c(s,'hi','best_net'))
a=M.assign(t=M.t_in.round(3)).set_index(['day','key','t']); b=D.assign(t=D.t_in.round(3)).set_index(['day','key','t']); a=a[~a.index.duplicated()]; b=b[~b.index.duplicated()]; j=a.join(b[['res','hi','best_net','st']],rsuffix='_06',how='inner')
print('joined',len(j),'| result differs by over 1 paisa',int(((j.res-j.res_06).abs()>.011).sum()),'| best bid % differs',int(((j.hi-j.hi_06).abs()>1e-3).sum()),'| best net differs over 1 rupee',int(((j.best-j.best_net).abs()>1).sum()))
