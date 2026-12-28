# idea 6: the score refuses the worst part of the live pair's signals. Threshold = percentile of the scores given on EARLIER judged days to all signals
from lib import *; import pickle,glob,csv; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L
ix={}
for i,(d,b,tt) in enumerate(zip(M.day,M.books,M.t_in)): 
    for x in b.split('|'): ix.setdefault((d,x),[]).append((tt,i))
def row(z):
    for x in ('apex_edge','edge_gate_only') if z['book']=='apex_edge' else ('spot_orb45',):
        c=[(abs(sec(tt)-z['a']),i) for tt,i in ix.get((z['day'],x),[]) if side[i]==(z['rr']=='CE')]
        if c and min(c)[0]<=3: return min(c)[1]
sec=lambda x:(x+19800)%86400-32400
r=np.random.default_rng(5); out=[]
for f in sys.argv[1:]:
    s,_=pickle.load(open(f's_{f}.pkl','rb')); ds=np.unique(di[np.isfinite(s)]); dn=[DAYS[d] for d in ds]
    base=L.acct(['apex_edge','orb_right'],dn); SG=[z for d in dn for b in ('apex_edge','orb_right') for z in L.legs(b,d)]; sc={id(z):(s[row(z)] if row(z) is not None else np.nan) for z in SG}
    v=np.array([sc[id(z)] for z in base['trades']]); c=np.array([z['cost'] for z in base['trades']]); k=np.isfinite(v); from scipy.stats import spearmanr
    print(f,'| pair trades',len(c),'scored',k.sum(),'| won AUC',round(wauc(v[k],(c[k]>0)*1.,np.ones(k.sum())),2),'rank correlation with result',round(spearmanr(v[k],c[k])[0],2),'(chance p',round(spearmanr(v[k],c[k])[1],2),')')
    for p in (20,35,50):
        th={DAYS[d]:(np.nanpercentile(s[(di<d)&np.isfinite(s)],p) if ((di<d)&np.isfinite(s)).any() else -9e9) for d in ds}
        R=L.acct(['apex_edge','orb_right'],dn,pick=lambda z,h:not sc[id(z)]<th[z['day']]); g=(R['days']-base['days']); cn=np.array([z['cost'] for z in R['trades']]); ref=[z for z in SG if sc[id(z)]<th[z['day']]]
        B=[]; ids=[id(z) for z in SG]
        for _ in range(300): bad=set(r.choice(ids,len(ref),replace=False)); B.append((L.acct(['apex_edge','orb_right'],dn,pick=lambda z,h:id(z) not in bad)['days']-base['days']).mean())
        print('  refuse worst',p,'% | refused',len(ref),'winners',sum(z['cost']>0 for z in ref),'losers',sum(z['cost']<=0 for z in ref),'their avg',round(np.mean([z['cost'] for z in ref]),2) if ref else None,'| lost',(cn<=0).sum(),'of',len(cn),'avg',round(cn.mean(),2),'| day gain',rng(g.values),'odd',round(g[::2].mean(),2),'even',round(g[1::2].mean(),2),'| random dropping',round(np.mean(B),2),'as good in',round(100*np.mean(np.array(B)>=g.mean())),'%')
        out+=[('VETO '+f,f'worst{p}%','apex_edge+orb_right',d,round(base['days'][d],2),round(R['days'][d],2),sum(z['day']==d for z in ref)) for d in dn]
csv.writer(open('rules_veto.csv','w',newline='')).writerows(out)
