import sys,re; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
END=B.N and (15*3600+25*60-9*3600); START=20*60
BADW={'2026-12-24':[(3*3600+33*60+28,3*3600+50*60+33),(5*3600+48*60+6,5*3600+50*60+31)],'2026-11-13':[(2*3600+30*60,3*3600+23*60)]}
def fam(b):
    if b.startswith(('conductor','trial')) : return None
    if b=='apex_edge': return 'Pullback (live)'
    if b=='spot_orb45': return 'Opening range (live)'
    if b.startswith('spot_orb45'): return None
    if b in('edge_bracket_only','edge_gate_only','edge_breakout'): return 'Pullback exits, test books'
    if b.startswith(('spot_pb45','spot_dual','lvl_trail','edge_gate_trail')): return 'Index pullback books'
    if b.startswith('spot_dc12'): return 'Index breakout books'
    if 'c20_' in b: return 'Leader family'
    if b.startswith('t28'): return 't28 family'
    if b=='spot_ft_prem10': return 'spot_ft_prem10'
    if b=='random_entry': return 'random_entry'
    if b.startswith('fade_switch'): return 'fade_switch'
    if b.startswith(('n0','p0','s0')): return b[:3]+' books'
    if b in('adv_expand','ch_break','noise_brk','premium_momentum'): return b
    return 'other'
def why(r,b=''):
    r=str(r)
    for k in('SL','FWD_TRAIL','BE_LOCK','STALL_LOCK','STALL','TIME','GIVEBACK','RENT_TRAIL','RAMP_LOCK','PREM_TRAIL','TP','EXP_TRAIL','HALF_LOCK','BE'):
        if r.startswith('COUNCIL '+k) : return {'SL':'premium stop','FWD_TRAIL':'index/future trail','BE_LOCK':'small +2% lock','BE':'small +2% lock','STALL_LOCK':'stall lock','STALL':'stalled 15 min','TIME':'time limit','TP':'target'}.get(k,'other lock/trail')
    if r.startswith('TIME (max hold') or r.startswith('TIME (expiry day, max') or r=='HOLD-LIMIT' or r.startswith('TIME (no prog'): return 'time limit'
    if r.startswith('TIME'): return 'end of day'
    if r.startswith('STOP (impulse') or r.startswith('STOP (back') or r.startswith('STOP (futures'): return 'index stop'
    if 'premium' in r and r.startswith('STOP'): return 'premium stop'
    if r=='STOP': return 'index/future stop'
    if r.startswith('TARGET'): return 'target'
    if r.startswith('BOOK at'): return 'index level reached'
    if r.startswith('LOCK') or r.startswith('STALL_LOCK') or r.startswith('TRAIL (') or r.startswith('EARLY') or r.startswith('BREAKEVEN'): return 'profit lock'
    if r=='TRAIL': return 'index/future trail'
    return 'other: '+r[:18]
def sales():
    d=B.trades(); d['fam']=[fam(b) for b in d.book]; d=d[d.fam.notna()].copy(); d['why']=[why(r) for r in d.reason]
    d['ti']=d.t_in.astype(int); d['to']=d.t_out.astype(int); d=d.sort_values(['fam','why','day','rr','strike','to'])
    g=d.groupby(['fam','why','day','rr','strike']).to.diff(); return d[~(g<=60)].copy()
def first(m): 
    q=np.flatnonzero(m); return q[0] if len(q) else 10**9
def apply(rule,b,j,e,i,ret):
    # b bid path, j second of the sale (base), e buy price. returns second of the new sale
    flat=6*3600; p=(b/e-1)*100
    if rule=='C1': end=min(i+3600,flat); s=p[j:end+1]; t=min(first(s>=20),first(s<=-10),len(s)-1)
    if rule=='C2': end=min(j+300,END); s=p[j:end+1]; t=min(first(s>=-5),first(s<=-15),len(s)-1)
    if rule=='C3': end=min(j+1800,max(flat,j)); s=p[j:end+1]; pk=np.fmax.accumulate(s); t=min(first(s<=pk-5),len(s)-1)
    if rule=='C4': end=min(j+300,END); s=p[j:end+1]; t=min(first(b[j:end+1]<=b[j]*.9),len(s)-1)
    return min(j+t+1,END)
