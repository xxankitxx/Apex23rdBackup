import sys; sys.path[:0]=['D:/ApexOptions/research/loss30/agents/29_work','D:/ApexOptions/research/loss30']
from load import *; import tools as L, re
H=R+'29_work/'; T3=list(L.L30); E1=list(L.E16)
def kind(a,i,s,b):
    t=f'{i} {s} {b}'.lower()
    if a=='20' or 'hindsight' in t: return 'hindsight'
    if a=='23' and ('by money' in s or 'by ' in s and ' on ' in s): return 'search pick'
    if re.search(r'control|ctl|coin toss|random|shuffl|idle',t) and not re.search(r'_ctl_',b): return 'control'
    if b in('RE','RANDOM40') or (a=='18' and i[:2] in('8c','8d','8e')): return 'control'
    if a=='18' and ('mean of changed' in i or i.strip().startswith('same,') ): return 'pooled note'
    return 'idea'
def build(days,tag,lo=None):
    MM=[];ZZ=[];NN=[];OO=[];CC=[];PP=[]
    for a in A+(['09y'] if tag=='two' else []):
        d=rd(a) if a!='09y' else None
        if a=='09y':
            d=pd.read_csv(R+'09_work/rules_two_years.csv',dtype={k:str for k in('idea','setting','book')}); d.columns=['idea','setting','book','day','old','new','ch']; d['ag']='09'
        d=d[d.day.isin(days)] if days is not None else d[d.day<'2026-10-19']
        if not len(d): continue
        gi=d.groupby(['ag','idea','setting','book'],sort=False).ngroup().values; k=gi.max()+1; ix=pd.Index(DD).get_indexer(d.day); 
        f=lambda c,fill=np.nan:(lambda m:(m.__setitem__((gi,ix),pd.to_numeric(d[c],errors='coerce').values),m)[1])(np.full((k,len(DD)),fill,'f4'))
        o,n,c=f('old'),f('new'),f('ch'); m=d.drop_duplicates(['ag','idea','setting','book'])[['ag','idea','setting','book']].reset_index(drop=True); p=f('old',0)*0; p=np.zeros((k,len(DD)),bool); p[gi,ix]=True
        MM.append(m);OO.append(o);NN.append(n);CC.append(c);PP.append(p)
    M=pd.concat(MM,ignore_index=True); o,n,c,p=[np.vstack(x) for x in(OO,NN,CC,PP)]; return M,o,n,c,p
DD=T3
if __name__=='__main__':
    for tag,days in(('l30',T3),('e16',E1),('two',None)):
        if tag=='two': DD=sorted(set().union(*[set(rd(a).day[lambda s:s<'2026-10-19']) for a in A if a in('02','03','04','07','08','14','15','18','21','22','23','24','25','27')]))
        else: DD=days
        M,o,n,c,p=build(days,tag); M['days_given']=p.sum(1); M['kind']=[kind(*r) for r in M[['ag','idea','setting','book']].itertuples(index=False)]
        M['blank']=((np.isnan(n)|np.isnan(o))&p).any(1); z=np.where(p,n-o,0); z=np.nan_to_num(z); M['noold']=(np.isnan(o)&p&~np.isnan(n)).any(1)
        M['chg']=np.nansum(c,1); M['nochange']=(np.abs(z)<.0015).all(1); M['chdays']=(np.abs(z)>1e-3).sum(1); key=[hash(np.round(x,2).tobytes()) for x in z+0.0]; M['dup']=pd.Series(key).duplicated().values&~M.nochange
        M['use']=(M.kind=='idea')&~M.nochange&~M.dup&~M.blank; M['gain']=z.mean(1); M['old']=np.nan_to_num(o).mean(1); M['new']=np.nan_to_num(n).mean(1)
        M.to_pickle(H+f'M_{tag}.pkl'); np.savez_compressed(H+f'Z_{tag}.npz',z=z.astype('f4'),o=np.nan_to_num(o),n=np.nan_to_num(n),c=np.nan_to_num(c).astype('f4'),p=p,days=np.array(DD))
        print('\n##',tag,len(M),'days',len(DD)); print(pd.crosstab(M.ag,M.kind,margins=True).T.to_string()); 
        T=M[M.kind=='idea']; print(T.groupby('ag').agg(rows=('use','size'),nochange=('nochange','sum'),dup=('dup','sum'),blank=('blank','sum'),noold=('noold','sum'),use=('use','sum'),use10=('chdays',lambda s:int(((s>=10)&T.use[s.index]).sum()))).T.to_string()); u=M.use; print('use',u.sum(),'on 10+ days',(u&(M.chdays>=10)).sum(),'distinct idea+setting',M[M.kind=='idea'].drop_duplicates(['ag','idea','setting']).shape[0],'ideas',M[M.kind=='idea'].drop_duplicates(['ag','idea']).shape[0])
