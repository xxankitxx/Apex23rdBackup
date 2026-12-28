import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import bench30 as Q, bench as B, numpy as np, pandas as pd, re, warnings; warnings.filterwarnings('ignore')
W='D:/ApexOptions/research/shadow30/agents/16_work/'
A={}
for l in open('D:/ApexOptions/research/shadow30/ASSIGN.md',encoding='utf8'):
    m=re.match(r'(\d\d)\. .*\(\d+\): (.*)',l)
    if m:
        for b in m[2].split(): A[b]=int(m[1])
SPLIT={'orbfade':'orbfade','spot_ft_prem10':'ft_prem','mem_brk':'mem_brk','sq_expand':'sq_expand','rev_fbreak':'fbreak','ch_break':'ch_break','adv_expand':'adv_expand','itm_vw':'itm_vw',
 'ec_noise_brk':'noise','noise_brk':'noise','summit_turn':'summit_turn','straddle_spike':'straddle','premium_momentum':'prem_mom','futures_only':'CONTROL','random_entry':'CONTROL'}
NAME={1:'swing',2:'orb',3:'dc12',4:'swing',5:'swing',6:'swing',7:'leader',8:'leader',10:'futures',11:'fade',14:'ACCOUNT',15:'ACCOUNT'}
def fam(b):
    if b=='spot_dc12_t12_r002': return 'swing'
    if b in SPLIT: return SPLIT[b]
    if b[:3] in('n01','n02','n06','s01','s03','p02','p05'): return b[:3]
    return NAME.get(A.get(b),'ACCOUNT')
def load(ds):
    T=(Q.t30() if ds=='30' else Q.early()); T['fam']=T.book.map(fam); return T
def sgn(rr): return np.where(rr=='CE',1,-1)
def fam_trades(T,gap=60):
    """one trade per family: books of a family entering the same side within `gap` s are one entry (first one kept)"""
    x=T[~T.fam.isin(['ACCOUNT','CONTROL'])].sort_values('t_in'); keep=[];last={}
    for r in x[['day','fam','rr','t_in']].itertuples():
        k=(r.day,r.fam,r.rr); 
        if k not in last or r.t_in-last[k]>gap: keep.append(r.Index); last[k]=r.t_in
    return x.loc[keep]
