from lib import *
import json
X=load(); P=X[X.book=='apex_edge'].sort_values('t_in').reset_index(drop=True); print('pullback',len(P),'z at trigger',P.zt.notna().sum(),'first day with it',P.day[P.zt.notna()].min(),'at fill only',(P.zt.isna()&P.zf.notna()).sum())
print('sign check: corr z with Nifty 60s signed',P[['z','r15t']].corr().iloc[0,1])
per={'last30':L.L30,'early16':L.E16,'all46':L.ALL}
for nm,ds in per.items():
    T=P[P.day.isin(ds)].reset_index(drop=True)
    for c in (-1,-1.25,-1.5,-1.75,-2): pr(f'A {nm} z<{c}',judge(T,T.z<c,ds))
    for c in ('cost1','costr'): pr(f'A {nm} z<-1.5 on {c}',judge(T,T.z<-1.5,ds,c))
T=P; print('\nSINCE THE RULE'); 
for nm,q in (('to 26 Nov',T.day<'2026-11-27'),('from 27 Nov',T.day>='2026-11-27'),('from 30 Nov',T.day>='2026-11-30')):
    ds=[d for d in L.ALL if (d<'2026-11-27' if nm[:2]=='to' else d>=('2026-11-27' if '27' in nm else '2026-11-30'))]; t=T[q].reset_index(drop=True); pr(nm,judge(t,t.z<-1.5,ds))
print(P[P.z<-1.5][['day','a','rr','ep_type','zt','zf','cost','cost1','costr','how']].round(2).to_string())
f=P[P.zt.notna()]; print('trigger vs fill reading: both under -1.5',((f.zt<-1.5)&(f.zf<-1.5)).sum(),'trigger only',((f.zt<-1.5)&~(f.zf<-1.5)).sum(),'fill only',(~(f.zt<-1.5)&(f.zf<-1.5)).sum()); t=f.reset_index(drop=True); pr('trigger-reading days, FILL reading',judge(t,t.zf<-1.5,L.ALL))
print('\nother books, 46 sessions'); 
for b in ('edge_gate_only','edge_gate_trail','edge_bracket_only','edge_breakout','spot_pb45','spot_pb45_r002','t28_gap','t28_all','spot_dual','lvl_trail','random_entry','c20_9y','spot_orb45','spot_dc12_t12'):
    t=X[(X.book==b)&X.z.notna()].reset_index(drop=True); pr(b,judge(t,t.z<-1.5,L.ALL,luck=300))
